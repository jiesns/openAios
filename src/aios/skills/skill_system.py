"""
AIOS v2 技能系统

支持技能加载、热重载和执行。
技能可以从工作空间、用户目录和内置目录加载。
"""

import asyncio
import logging
import importlib
import importlib.util
import sys
from typing import Any, Dict, List, Optional, Callable, Set
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
import inspect
import traceback


logger = logging.getLogger(__name__)


@dataclass
class SkillMetadata:
    """技能元数据"""
    name: str
    description: str
    version: str = "1.0.0"
    author: str = "unknown"
    tags: List[str] = field(default_factory=list)
    parameters: Dict[str, Any] = field(default_factory=dict)
    returns: Optional[str] = None


@dataclass
class Skill:
    """技能数据类"""
    id: str
    name: str
    metadata: SkillMetadata
    handler: Callable
    source_path: Path
    loaded_at: datetime = field(default_factory=datetime.now)
    last_modified: Optional[datetime] = None
    execution_count: int = 0
    error_count: int = 0
    
    async def execute(self, **kwargs) -> Any:
        """
        执行技能
        
        Args:
            **kwargs: 技能参数
            
        Returns:
            执行结果
        """
        try:
            # 判断是否为协程函数
            if asyncio.iscoroutinefunction(self.handler):
                result = await self.handler(**kwargs)
            else:
                result = await asyncio.to_thread(self.handler, **kwargs)
            
            self.execution_count += 1
            return result
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"技能执行失败: {self.name}, 错误: {e}")
            raise


class SkillSystem:
    """
    技能系统
    
    管理技能的加载、热重载和执行。
    """
    
    def __init__(
        self,
        agent_id: str,
        workspace_path: Optional[str] = None,
        user_path: Optional[str] = None,
        bundled_path: Optional[str] = None,
        hot_reload: bool = True
    ):
        """
        初始化技能系统
        
        Args:
            agent_id: 代理 ID
            workspace_path: 工作空间技能路径
            user_path: 用户技能路径
            bundled_path: 内置技能路径
            hot_reload: 是否启用热重载
        """
        self.agent_id = agent_id
        self.hot_reload = hot_reload
        
        # 技能路径
        self.workspace_path = Path(workspace_path) if workspace_path else None
        self.user_path = Path(user_path).expanduser() if user_path else None
        self.bundled_path = Path(bundled_path) if bundled_path else None
        
        # 技能存储
        self._skills: Dict[str, Skill] = {}
        self._skill_paths: Dict[str, Path] = {}  # skill_id -> path
        
        # 文件监控
        self._file_mtimes: Dict[Path, float] = {}
        self._watch_task: Optional[asyncio.Task] = None
        
        # 锁
        self._lock = asyncio.Lock()
    
    async def initialize(self) -> None:
        """初始化技能系统"""
        # 创建目录
        if self.workspace_path:
            self.workspace_path.mkdir(parents=True, exist_ok=True)
        if self.user_path:
            self.user_path.mkdir(parents=True, exist_ok=True)
        
        # 加载技能
        await self.load_all_skills()
        
        # 启动热重载
        if self.hot_reload:
            await self.start_hot_reload()
        
        logger.info(f"技能系统初始化完成: {len(self._skills)} 个技能")
    
    async def load_all_skills(self) -> int:
        """
        加载所有技能
        
        Returns:
            加载的技能数量
        """
        loaded_count = 0
        
        # 按优先级加载：工作空间 > 用户 > 内置
        for skill_dir in [self.workspace_path, self.user_path, self.bundled_path]:
            if skill_dir and skill_dir.exists():
                count = await self._load_skills_from_dir(skill_dir)
                loaded_count += count
        
        logger.info(f"加载技能: {loaded_count} 个")
        return loaded_count
    
    async def _load_skills_from_dir(self, directory: Path) -> int:
        """从目录加载技能"""
        loaded_count = 0
        
        # 查找所有 Python 文件
        for skill_file in directory.glob("*.py"):
            if skill_file.name.startswith("_"):
                continue
            
            try:
                skill = await self._load_skill_file(skill_file)
                if skill:
                    await self._register_skill(skill)
                    loaded_count += 1
            except Exception as e:
                logger.error(f"加载技能失败: {skill_file}, 错误: {e}")
        
        return loaded_count
    
    async def _load_skill_file(self, file_path: Path) -> Optional[Skill]:
        """
        加载技能文件
        
        Args:
            file_path: 技能文件路径
            
        Returns:
            技能对象或 None
        """
        try:
            # 动态导入模块
            module_name = f"aios_skill_{file_path.stem}_{id(file_path)}"
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            
            if not spec or not spec.loader:
                logger.error(f"无法加载技能模块: {file_path}")
                return None
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # 查找技能函数和元数据
            skill_handler = None
            skill_metadata = None
            
            # 查找 skill 函数或 execute 函数
            for name in ["skill", "execute", "main"]:
                if hasattr(module, name):
                    skill_handler = getattr(module, name)
                    if callable(skill_handler):
                        break
            
            if not skill_handler:
                logger.warning(f"技能文件缺少入口函数: {file_path}")
                return None
            
            # 查找元数据
            if hasattr(module, "METADATA"):
                metadata_dict = getattr(module, "METADATA")
                skill_metadata = SkillMetadata(
                    name=metadata_dict.get("name", file_path.stem),
                    description=metadata_dict.get("description", ""),
                    version=metadata_dict.get("version", "1.0.0"),
                    author=metadata_dict.get("author", "unknown"),
                    tags=metadata_dict.get("tags", []),
                    parameters=metadata_dict.get("parameters", {}),
                    returns=metadata_dict.get("returns")
                )
            else:
                # 从函数签名推断元数据
                skill_metadata = self._infer_metadata(skill_handler, file_path.stem)
            
            # 创建技能对象
            skill_id = f"{self.agent_id}_{file_path.stem}"
            skill = Skill(
                id=skill_id,
                name=skill_metadata.name,
                metadata=skill_metadata,
                handler=skill_handler,
                source_path=file_path,
                last_modified=datetime.fromtimestamp(file_path.stat().st_mtime)
            )
            
            # 记录文件修改时间
            self._file_mtimes[file_path] = file_path.stat().st_mtime
            
            logger.debug(f"加载技能: {skill.name} from {file_path}")
            
            return skill
            
        except Exception as e:
            logger.error(f"加载技能文件失败: {file_path}, 错误: {e}\n{traceback.format_exc()}")
            return None
    
    def _infer_metadata(self, handler: Callable, default_name: str) -> SkillMetadata:
        """从函数签名推断元数据"""
        # 获取函数签名
        sig = inspect.signature(handler)
        
        # 提取参数
        parameters = {}
        for param_name, param in sig.parameters.items():
            param_info = {"required": param.default == inspect.Parameter.empty}
            
            if param.annotation != inspect.Parameter.empty:
                param_info["type"] = str(param.annotation)
            
            if param.default != inspect.Parameter.empty:
                param_info["default"] = param.default
            
            parameters[param_name] = param_info
        
        # 提取返回类型
        returns = None
        if sig.return_annotation != inspect.Signature.empty:
            returns = str(sig.return_annotation)
        
        # 提取文档字符串
        description = inspect.getdoc(handler) or ""
        
        return SkillMetadata(
            name=default_name,
            description=description,
            parameters=parameters,
            returns=returns
        )
    
    async def _register_skill(self, skill: Skill) -> None:
        """注册技能"""
        async with self._lock:
            self._skills[skill.id] = skill
            self._skill_paths[skill.id] = skill.source_path
            logger.debug(f"注册技能: {skill.id}")
    
    async def unregister_skill(self, skill_id: str) -> bool:
        """
        注销技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        async with self._lock:
            if skill_id in self._skills:
                skill = self._skills[skill_id]
                del self._skills[skill_id]
                self._skill_paths.pop(skill_id, None)
                self._file_mtimes.pop(skill.source_path, None)
                logger.info(f"注销技能: {skill_id}")
                return True
            return False
    
    async def reload_skill(self, skill_id: str) -> bool:
        """
        重新加载技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        if skill_id not in self._skills:
            return False
        
        old_skill = self._skills[skill_id]
        file_path = old_skill.source_path
        
        # 重新加载
        new_skill = await self._load_skill_file(file_path)
        if new_skill:
            await self._register_skill(new_skill)
            logger.info(f"重新加载技能: {skill_id}")
            return True
        
        return False
    
    async def execute_skill(self, skill_id: str, **kwargs) -> Any:
        """
        执行技能
        
        Args:
            skill_id: 技能 ID
            **kwargs: 技能参数
            
        Returns:
            执行结果
            
        Raises:
            KeyError: 技能不存在
        """
        if skill_id not in self._skills:
            raise KeyError(f"技能不存在: {skill_id}")
        
        skill = self._skills[skill_id]
        
        logger.debug(f"执行技能: {skill_id} with {kwargs}")
        
        return await skill.execute(**kwargs)
    
    async def get_skill(self, skill_id: str) -> Optional[Skill]:
        """
        获取技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            技能对象或 None
        """
        return self._skills.get(skill_id)
    
    async def list_skills(
        self,
        tags: Optional[List[str]] = None,
        name_pattern: Optional[str] = None
    ) -> List[Skill]:
        """
        列出技能
        
        Args:
            tags: 标签过滤
            name_pattern: 名称模式
            
        Returns:
            技能列表
        """
        skills = list(self._skills.values())
        
        # 标签过滤
        if tags:
            skills = [s for s in skills if any(tag in s.metadata.tags for tag in tags)]
        
        # 名称过滤
        if name_pattern:
            pattern = name_pattern.lower()
            skills = [s for s in skills if pattern in s.name.lower()]
        
        return skills
    
    async def start_hot_reload(self) -> None:
        """启动热重载"""
        if self._watch_task:
            logger.warning("热重载已启动")
            return
        
        self._watch_task = asyncio.create_task(self._watch_files())
        logger.info("启动技能热重载")
    
    async def stop_hot_reload(self) -> None:
        """停止热重载"""
        if self._watch_task:
            self._watch_task.cancel()
            try:
                await self._watch_task
            except asyncio.CancelledError:
                pass
            self._watch_task = None
            logger.info("停止技能热重载")
    
    async def _watch_files(self) -> None:
        """监控文件变化"""
        while True:
            try:
                await asyncio.sleep(2.0)  # 每 2 秒检查一次
                
                # 检查文件修改
                for skill_id, file_path in list(self._skill_paths.items()):
                    if not file_path.exists():
                        # 文件被删除
                        await self.unregister_skill(skill_id)
                        continue
                    
                    current_mtime = file_path.stat().st_mtime
                    last_mtime = self._file_mtimes.get(file_path, 0)
                    
                    if current_mtime > last_mtime:
                        # 文件被修改
                        logger.info(f"检测到技能文件变化: {file_path}")
                        await self.reload_skill(skill_id)
                
                # 检查新文件
                for skill_dir in [self.workspace_path, self.user_path]:
                    if skill_dir and skill_dir.exists():
                        for skill_file in skill_dir.glob("*.py"):
                            if skill_file.name.startswith("_"):
                                continue
                            
                            if skill_file not in self._file_mtimes:
                                # 新文件
                                logger.info(f"检测到新技能文件: {skill_file}")
                                skill = await self._load_skill_file(skill_file)
                                if skill:
                                    await self._register_skill(skill)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"文件监控错误: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取技能统计信息
        
        Returns:
            统计信息
        """
        total_executions = sum(s.execution_count for s in self._skills.values())
        total_errors = sum(s.error_count for s in self._skills.values())
        
        return {
            "skill_count": len(self._skills),
            "total_executions": total_executions,
            "total_errors": total_errors,
            "hot_reload_enabled": self.hot_reload,
            "agent_id": self.agent_id
        }
    
    async def cleanup(self) -> None:
        """清理技能系统"""
        await self.stop_hot_reload()
        self._skills.clear()
        self._skill_paths.clear()
        self._file_mtimes.clear()
        logger.info("技能系统已清理")
    
    def __repr__(self) -> str:
        return f"SkillSystem(agent={self.agent_id}, skills={len(self._skills)})"
