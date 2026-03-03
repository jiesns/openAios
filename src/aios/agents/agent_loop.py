"""
AIOS v2 代理循环

实现代理的主循环逻辑，处理任务执行和消息响应。
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from pathlib import Path
from ..core.event_loop import EventType, get_event_loop
from ..llm import LLMFactory, Message, MessageRole
from ..core.config import Config
from ..heartbeat import ProactiveHeartbeat
from ..core import SessionCompaction


logger = logging.getLogger(__name__)


class AgentLoop:
    """
    代理循环
    
    代理的主循环，负责处理任务和生成响应。
    """
    
    def __init__(
        self,
        agent_id: str,
        role: str,
        config: Config,
        llm_provider: Optional[str] = None,
        session_manager=None,
        memory_system=None
    ):
        """
        初始化代理循环
        
        Args:
            agent_id: 代理 ID
            role: 代理角色
            config: 配置对象
            llm_provider: LLM 提供商（可选）
            session_manager: 会话管理器（可选）
            memory_system: 记忆系统（可选）
        """
        self.agent_id = agent_id
        self.role = role
        self.config = config
        
        # 创建 LLM 客户端
        self.llm = LLMFactory.create_from_config(config, llm_provider)
        
        # 事件循环
        self.event_loop = get_event_loop()
        
        # 运行状态
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        # 消息队列
        self._message_queue: asyncio.Queue = asyncio.Queue()
        
        # 会话管理器和记忆系统
        self._session_manager = session_manager
        self._memory_system = memory_system
        
        # 会话压缩系统（新增）
        self._compaction: Optional[SessionCompaction] = None
        if session_manager and memory_system:
            self._compaction = SessionCompaction(
                session_manager=session_manager,
                memory_system=memory_system,
                llm_client=self.llm,
                context_limit=8000,  # 可以从配置读取
                compression_threshold=0.75,
                reserve_tokens=2000
            )
            logger.info(f"会话压缩已配置: {agent_id}")
        
        # 主动心跳系统
        self._heartbeat: Optional[ProactiveHeartbeat] = None
        if config.heartbeat.enabled:
            workspace_path = Path(config.agents.workspace_root) / agent_id
            
            # 解析活跃时间
            active_hours = (
                int(config.heartbeat.active_hours["start"].split(":")[0]),
                int(config.heartbeat.active_hours["end"].split(":")[0])
            )
            
            # 格式化间隔（从秒转换为字符串）
            interval_seconds = config.heartbeat.interval
            if interval_seconds >= 3600:
                interval_str = f"{interval_seconds // 3600}h"
            else:
                interval_str = f"{interval_seconds // 60}m"
            
            self._heartbeat = ProactiveHeartbeat(
                agent_id=agent_id,
                agent_callback=self._handle_heartbeat,
                interval=interval_str,
                active_hours=active_hours,
                workspace_path=workspace_path,
                notification_callback=self._handle_heartbeat_notification
            )
            
            logger.info(f"主动心跳已配置: {agent_id}, 间隔: {interval_str}")
    
    async def start(self) -> None:
        """启动代理循环"""
        if self._running:
            logger.warning(f"代理循环已在运行: {self.agent_id}")
            return
        
        self._running = True
        
        # 注册事件处理器
        self.event_loop.register(EventType.AGENT_MESSAGE, self._handle_message_event)
        
        # 启动主循环
        self._task = asyncio.create_task(self._main_loop())
        
        # 启动主动心跳
        if self._heartbeat:
            await self._heartbeat.start()
            logger.info(f"主动心跳已启动: {self.agent_id}")
        
        # 发送代理创建事件
        await self.event_loop.emit(
            EventType.AGENT_CREATE,
            {"agent_id": self.agent_id, "role": self.role}
        )
        
        logger.info(f"代理循环已启动: {self.agent_id} (role={self.role})")
    
    async def stop(self) -> None:
        """停止代理循环"""
        if not self._running:
            logger.warning(f"代理循环未运行: {self.agent_id}")
            return
        
        logger.info(f"正在停止代理循环: {self.agent_id}")
        
        self._running = False
        
        # 停止主动心跳
        if self._heartbeat:
            await self._heartbeat.stop()
            logger.info(f"主动心跳已停止: {self.agent_id}")
        
        # 注销事件处理器
        self.event_loop.unregister(EventType.AGENT_MESSAGE, self._handle_message_event)
        
        # 等待主循环结束
        if self._task:
            await self._task
        
        # 发送代理销毁事件
        await self.event_loop.emit(
            EventType.AGENT_DESTROY,
            {"agent_id": self.agent_id}
        )
        
        logger.info(f"代理循环已停止: {self.agent_id}")
    
    async def _handle_message_event(self, event) -> None:
        """
        处理消息事件
        
        Args:
            event: 事件对象
        """
        # 检查消息是否发给此代理
        if event.data.get("agent_id") == self.agent_id:
            await self._message_queue.put(event.data)
    
    async def _main_loop(self) -> None:
        """代理主循环"""
        logger.info(f"代理主循环启动: {self.agent_id}")
        
        while self._running:
            try:
                # 等待消息，设置超时以便检查 _running 状态
                message_data = await asyncio.wait_for(
                    self._message_queue.get(),
                    timeout=1.0
                )
                
                # 处理消息
                await self._process_message(message_data)
                
            except asyncio.TimeoutError:
                # 超时，继续循环
                continue
            except Exception as e:
                logger.error(f"代理循环错误: {e}", exc_info=True)
        
        logger.info(f"代理主循环停止: {self.agent_id}")
    
    async def _process_message(self, message_data: Dict[str, Any]) -> None:
        """
        处理消息
        
        Args:
            message_data: 消息数据
        """
        session_id = message_data.get("session_id")
        content = message_data.get("content", "")
        history = message_data.get("history", [])
        
        logger.debug(f"代理处理消息: agent={self.agent_id}, session={session_id}")
        
        try:
            # 检查并压缩会话（如果需要）
            if self._compaction and session_id:
                compaction_result = await self._compaction.check_and_compact(session_id)
                if compaction_result.get("compressed"):
                    logger.info(
                        f"会话已压缩: {session_id}, "
                        f"节省 {compaction_result.get('tokens_saved', 0)} tokens"
                    )
            
            # 构建消息列表
            messages = []
            
            # 添加系统提示
            system_prompt = self._get_system_prompt()
            messages.append(Message(role=MessageRole.SYSTEM, content=system_prompt))
            
            # 添加历史消息
            for msg in history:
                role = MessageRole.USER if msg["role"] == "user" else MessageRole.ASSISTANT
                messages.append(Message(role=role, content=msg["content"]))
            
            # 添加当前消息
            messages.append(Message(role=MessageRole.USER, content=content))
            
            # 调用 LLM
            response = await self.llm.complete(messages)
            
            # 更新 token 计数（如果有会话管理器）
            if self._session_manager and session_id:
                # 估算 token 使用量
                if self._compaction:
                    request_tokens = sum(self._compaction.estimate_tokens(m.content) for m in messages)
                    response_tokens = self._compaction.estimate_tokens(response.content)
                    await self._session_manager.update_token_count(
                        session_id, 
                        request_tokens + response_tokens
                    )
            
            # 发送响应事件
            await self.event_loop.emit(
                EventType.AGENT_RESPONSE,
                {
                    "agent_id": self.agent_id,
                    "session_id": session_id,
                    "content": response.content,
                    "usage": response.usage
                }
            )
            
        except Exception as e:
            logger.error(f"处理消息失败: {e}", exc_info=True)
            
            # 发送错误响应
            await self.event_loop.emit(
                EventType.AGENT_RESPONSE,
                {
                    "agent_id": self.agent_id,
                    "session_id": session_id,
                    "content": f"抱歉，处理消息时出错: {str(e)}",
                    "error": True
                }
            )
    
    def _get_system_prompt(self) -> str:
        """
        获取系统提示
        
        Returns:
            系统提示文本
        """
        # 根据角色获取系统提示
        role_config = self.config.agents.roles.get(self.role)
        
        if role_config:
            return f"你是一个 {self.role} 代理。{role_config.description}"
        
        return f"你是一个 {self.role} 代理。"
    
    async def send_message(
        self,
        session_id: str,
        content: str,
        history: Optional[list] = None
    ) -> None:
        """
        发送消息给代理
        
        Args:
            session_id: 会话 ID
            content: 消息内容
            history: 历史消息（可选）
        """
        await self._message_queue.put({
            "agent_id": self.agent_id,
            "session_id": session_id,
            "content": content,
            "history": history or []
        })
    
    def is_running(self) -> bool:
        """
        检查代理循环是否运行
        
        Returns:
            是否运行
        """
        return self._running
    
    def __repr__(self) -> str:
        status = "运行中" if self._running else "已停止"
        return f"AgentLoop(id={self.agent_id}, role={self.role}, status={status})"

    async def _handle_heartbeat(self, prompt: str) -> str:
        """
        处理心跳检查
        
        Args:
            prompt: 心跳提示
            
        Returns:
            响应内容
        """
        try:
            # 构建消息
            messages = [
                Message(role=MessageRole.SYSTEM, content=self._get_system_prompt()),
                Message(role=MessageRole.USER, content=prompt)
            ]
            
            # 调用 LLM
            response = await self.llm.complete(messages)
            
            return response.content
            
        except Exception as e:
            logger.error(f"处理心跳失败: {e}", exc_info=True)
            return "HEARTBEAT_OK"
    
    async def _handle_heartbeat_notification(self, message: str) -> None:
        """
        处理心跳通知
        
        Args:
            message: 通知消息
        """
        # 发送心跳通知事件
        await self.event_loop.emit(
            EventType.AGENT_RESPONSE,
            {
                "agent_id": self.agent_id,
                "session_id": "heartbeat",
                "content": f"[心跳通知] {message}",
                "is_heartbeat": True
            }
        )
        
        logger.info(f"心跳通知已发送: {self.agent_id}")
