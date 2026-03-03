"""
AIOS v2 工具策略系统

提供工具权限控制和沙箱执行功能。
"""

import asyncio
import logging
import subprocess
import tempfile
import os
from typing import Any, Dict, List, Optional, Callable, Set
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import json


logger = logging.getLogger(__name__)


class PermissionLevel(Enum):
    """权限级别"""
    READ_ONLY = "read_only"          # 只读
    SAFE_WRITE = "safe_write"        # 安全写入
    ELEVATED = "elevated"            # 提升权限
    UNRESTRICTED = "unrestricted"    # 无限制


class OperationType(Enum):
    """操作类型"""
    FILE_READ = "file_read"
    FILE_WRITE = "file_write"
    FILE_DELETE = "file_delete"
    NETWORK_REQUEST = "network_request"
    PROCESS_EXECUTE = "process_execute"
    SYSTEM_CALL = "system_call"


@dataclass
class ToolPolicy:
    """工具策略"""
    tool_name: str
    permission_level: PermissionLevel
    allowed_operations: Set[OperationType] = field(default_factory=set)
    denied_operations: Set[OperationType] = field(default_factory=set)
    require_confirmation: bool = False
    sandbox_enabled: bool = True
    max_execution_time: int = 30  # 秒
    allowed_paths: List[Path] = field(default_factory=list)
    denied_paths: List[Path] = field(default_factory=list)
    
    def is_operation_allowed(self, operation: OperationType) -> bool:
        """
        检查操作是否允许
        
        Args:
            operation: 操作类型
            
        Returns:
            是否允许
        """
        # 显式拒绝优先
        if operation in self.denied_operations:
            return False
        
        # 显式允许
        if operation in self.allowed_operations:
            return True
        
        # 根据权限级别判断
        if self.permission_level == PermissionLevel.UNRESTRICTED:
            return True
        elif self.permission_level == PermissionLevel.ELEVATED:
            return operation not in [OperationType.SYSTEM_CALL]
        elif self.permission_level == PermissionLevel.SAFE_WRITE:
            return operation in [OperationType.FILE_READ, OperationType.FILE_WRITE]
        else:  # READ_ONLY
            return operation == OperationType.FILE_READ
    
    def is_path_allowed(self, path: Path) -> bool:
        """
        检查路径是否允许访问
        
        Args:
            path: 文件路径
            
        Returns:
            是否允许
        """
        path = path.resolve()
        
        # 检查拒绝列表
        for denied_path in self.denied_paths:
            if path == denied_path or denied_path in path.parents:
                return False
        
        # 如果没有允许列表，默认允许
        if not self.allowed_paths:
            return True
        
        # 检查允许列表
        for allowed_path in self.allowed_paths:
            if path == allowed_path or allowed_path in path.parents:
                return True
        
        return False


@dataclass
class ExecutionContext:
    """执行上下文"""
    tool_name: str
    operation: OperationType
    parameters: Dict[str, Any]
    agent_id: str
    session_id: Optional[str] = None
    workspace_path: Optional[Path] = None


@dataclass
class ExecutionResult:
    """执行结果"""
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    sandbox_used: bool = False


class ToolPolicySystem:
    """
    工具策略系统
    
    管理工具权限和沙箱执行。
    """
    
    def __init__(
        self,
        default_permission: PermissionLevel = PermissionLevel.READ_ONLY,
        enable_sandbox: bool = True
    ):
        """
        初始化工具策略系统
        
        Args:
            default_permission: 默认权限级别
            enable_sandbox: 是否启用沙箱
        """
        self.default_permission = default_permission
        self.enable_sandbox = enable_sandbox
        
        # 策略存储
        self._policies: Dict[str, ToolPolicy] = {}
        
        # 确认回调
        self._confirmation_callback: Optional[Callable] = None
        
        # 执行历史
        self._execution_history: List[ExecutionContext] = []
        self._max_history = 1000
        
        # 锁
        self._lock = asyncio.Lock()
    
    def register_policy(self, policy: ToolPolicy) -> None:
        """
        注册工具策略
        
        Args:
            policy: 工具策略
        """
        self._policies[policy.tool_name] = policy
        logger.debug(f"注册工具策略: {policy.tool_name}")
    
    def unregister_policy(self, tool_name: str) -> bool:
        """
        注销工具策略
        
        Args:
            tool_name: 工具名称
            
        Returns:
            是否成功
        """
        if tool_name in self._policies:
            del self._policies[tool_name]
            logger.debug(f"注销工具策略: {tool_name}")
            return True
        return False
    
    def get_policy(self, tool_name: str) -> ToolPolicy:
        """
        获取工具策略
        
        Args:
            tool_name: 工具名称
            
        Returns:
            工具策略
        """
        if tool_name in self._policies:
            return self._policies[tool_name]
        
        # 返回默认策略
        return ToolPolicy(
            tool_name=tool_name,
            permission_level=self.default_permission,
            sandbox_enabled=self.enable_sandbox
        )
    
    def set_confirmation_callback(self, callback: Callable) -> None:
        """
        设置确认回调
        
        Args:
            callback: 确认回调函数
        """
        self._confirmation_callback = callback
    
    async def check_permission(
        self,
        context: ExecutionContext
    ) -> tuple[bool, Optional[str]]:
        """
        检查权限
        
        Args:
            context: 执行上下文
            
        Returns:
            (是否允许, 拒绝原因)
        """
        policy = self.get_policy(context.tool_name)
        
        # 检查操作权限
        if not policy.is_operation_allowed(context.operation):
            return False, f"操作不允许: {context.operation.value}"
        
        # 检查路径权限
        if "path" in context.parameters:
            path = Path(context.parameters["path"])
            if not policy.is_path_allowed(path):
                return False, f"路径访问被拒绝: {path}"
        
        # 需要确认
        if policy.require_confirmation and self._confirmation_callback:
            confirmed = await self._confirmation_callback(context)
            if not confirmed:
                return False, "用户拒绝确认"
        
        return True, None
    
    async def execute_tool(
        self,
        context: ExecutionContext,
        handler: Callable
    ) -> ExecutionResult:
        """
        执行工具
        
        Args:
            context: 执行上下文
            handler: 工具处理函数
            
        Returns:
            执行结果
        """
        import time
        start_time = time.time()
        
        # 检查权限
        allowed, reason = await self.check_permission(context)
        if not allowed:
            logger.warning(f"工具执行被拒绝: {context.tool_name}, 原因: {reason}")
            return ExecutionResult(
                success=False,
                error=reason,
                execution_time=time.time() - start_time
            )
        
        # 获取策略
        policy = self.get_policy(context.tool_name)
        
        # 记录执行历史
        await self._add_to_history(context)
        
        # 执行工具
        try:
            if policy.sandbox_enabled and self.enable_sandbox:
                # 沙箱执行
                result = await self._execute_in_sandbox(
                    context,
                    handler,
                    policy.max_execution_time
                )
                sandbox_used = True
            else:
                # 直接执行
                result = await self._execute_direct(
                    handler,
                    context.parameters,
                    policy.max_execution_time
                )
                sandbox_used = False
            
            execution_time = time.time() - start_time
            
            logger.debug(f"工具执行成功: {context.tool_name}, 耗时: {execution_time:.2f}s")
            
            return ExecutionResult(
                success=True,
                result=result,
                execution_time=execution_time,
                sandbox_used=sandbox_used
            )
            
        except asyncio.TimeoutError:
            execution_time = time.time() - start_time
            error_msg = f"执行超时: {policy.max_execution_time}s"
            logger.error(f"工具执行超时: {context.tool_name}")
            
            return ExecutionResult(
                success=False,
                error=error_msg,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"执行错误: {str(e)}"
            logger.error(f"工具执行失败: {context.tool_name}, 错误: {e}")
            
            return ExecutionResult(
                success=False,
                error=error_msg,
                execution_time=execution_time
            )
    
    async def _execute_direct(
        self,
        handler: Callable,
        parameters: Dict[str, Any],
        timeout: int
    ) -> Any:
        """直接执行"""
        if asyncio.iscoroutinefunction(handler):
            result = await asyncio.wait_for(
                handler(**parameters),
                timeout=timeout
            )
        else:
            result = await asyncio.wait_for(
                asyncio.to_thread(handler, **parameters),
                timeout=timeout
            )
        
        return result
    
    async def _execute_in_sandbox(
        self,
        context: ExecutionContext,
        handler: Callable,
        timeout: int
    ) -> Any:
        """
        在沙箱中执行
        
        这是一个简化的沙箱实现，实际生产环境应使用更强的隔离机制
        """
        # 创建临时工作目录
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 限制工作目录
            original_cwd = os.getcwd()
            
            try:
                os.chdir(temp_path)
                
                # 执行
                result = await self._execute_direct(handler, context.parameters, timeout)
                
                return result
                
            finally:
                os.chdir(original_cwd)
    
    async def _add_to_history(self, context: ExecutionContext) -> None:
        """添加到执行历史"""
        async with self._lock:
            self._execution_history.append(context)
            
            # 限制历史记录数量
            if len(self._execution_history) > self._max_history:
                self._execution_history.pop(0)
    
    def get_execution_history(
        self,
        tool_name: Optional[str] = None,
        agent_id: Optional[str] = None,
        limit: int = 100
    ) -> List[ExecutionContext]:
        """
        获取执行历史
        
        Args:
            tool_name: 工具名称过滤
            agent_id: 代理 ID 过滤
            limit: 返回数量
            
        Returns:
            执行历史列表
        """
        history = self._execution_history
        
        # 过滤
        if tool_name:
            history = [h for h in history if h.tool_name == tool_name]
        if agent_id:
            history = [h for h in history if h.agent_id == agent_id]
        
        # 返回最近的记录
        return history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        tool_usage = {}
        for context in self._execution_history:
            tool_name = context.tool_name
            tool_usage[tool_name] = tool_usage.get(tool_name, 0) + 1
        
        return {
            "policy_count": len(self._policies),
            "execution_count": len(self._execution_history),
            "tool_usage": tool_usage,
            "default_permission": self.default_permission.value,
            "sandbox_enabled": self.enable_sandbox
        }
    
    def clear_history(self) -> None:
        """清除执行历史"""
        self._execution_history.clear()
        logger.info("清除工具执行历史")
    
    def __repr__(self) -> str:
        return f"ToolPolicySystem(policies={len(self._policies)}, executions={len(self._execution_history)})"
