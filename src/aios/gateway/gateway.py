"""
AIOS v2 Gateway 控制平面

统一的控制平面，管理所有代理、会话和消息路由。
实现 OpenClaw 的 Gateway 架构。
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Set
from datetime import datetime

from aios.core.config import Config
from aios.core.event_loop import EventLoop, EventType
from aios.core.session_manager import SessionManager, SessionState
from aios.db.database import DatabaseManager


logger = logging.getLogger(__name__)


class Gateway:
    """
    Gateway 控制平面
    
    统一管理所有代理、会话和消息路由。
    作为系统的中央控制器。
    """
    
    def __init__(self, config: Config):
        """
        初始化 Gateway
        
        Args:
            config: 配置对象
        """
        self.config = config
        self.running = False
        
        # 核心组件
        self.event_loop = EventLoop()
        self.db = DatabaseManager(config.persistence.db_path)
        self.session_manager = SessionManager(self.db)
        
        # 代理池
        self.agent_pool: Dict[str, Any] = {}  # agent_id -> agent
        self.agent_sessions: Dict[str, str] = {}  # agent_id -> session_id
        
        # 路由表
        self.session_routes: Dict[str, str] = {}  # session_id -> agent_id
        
        # 统计信息
        self.stats = {
            "messages_processed": 0,
            "tasks_completed": 0,
            "errors": 0,
            "start_time": None
        }
        
        # 注册事件处理器
        self._register_handlers()
    
    def _register_handlers(self) -> None:
        """注册事件处理器"""
        self.event_loop.register(EventType.SESSION_CREATE, self._handle_session_create)
        self.event_loop.register(EventType.SESSION_CLOSE, self._handle_session_close)
        self.event_loop.register(EventType.SESSION_MESSAGE, self._handle_session_message)
        self.event_loop.register(EventType.AGENT_CREATE, self._handle_agent_create)
        self.event_loop.register(EventType.AGENT_DESTROY, self._handle_agent_destroy)
        self.event_loop.register(EventType.AGENT_RESPONSE, self._handle_agent_response)
        self.event_loop.register(EventType.TASK_COMPLETE, self._handle_task_complete)
        self.event_loop.register(EventType.SYSTEM_ERROR, self._handle_system_error)
    
    async def start(self) -> None:
        """启动 Gateway"""
        if self.running:
            logger.warning("Gateway 已在运行")
            return
        
        logger.info("正在启动 Gateway...")
        
        # 启动事件循环
        await self.event_loop.start()
        
        # 更新状态
        self.running = True
        self.stats["start_time"] = datetime.now()
        
        logger.info(f"Gateway 已启动 - {self.config.gateway.host}:{self.config.gateway.port}")
    
    async def stop(self) -> None:
        """停止 Gateway"""
        if not self.running:
            logger.warning("Gateway 未运行")
            return
        
        logger.info("正在停止 Gateway...")
        
        # 关闭所有会话
        active_sessions = await self.session_manager.get_active_sessions()
        for session in active_sessions:
            await self.session_manager.close_session(session.id)
        
        # 销毁所有代理
        for agent_id in list(self.agent_pool.keys()):
            await self._destroy_agent(agent_id)
        
        # 停止事件循环
        await self.event_loop.stop()
        
        # 关闭数据库
        self.db.close()
        
        # 更新状态
        self.running = False
        
        logger.info("Gateway 已停止")
    
    # ==================== 会话管理 ====================
    
    async def create_session(self, user_id: str, 
                           metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        创建新会话
        
        Args:
            user_id: 用户 ID
            metadata: 会话元数据
            
        Returns:
            会话 ID
        """
        session = await self.session_manager.create_session(user_id, metadata)
        
        # 发送事件
        await self.event_loop.emit(
            EventType.SESSION_CREATE,
            {"session_id": session.id, "user_id": user_id},
            source="gateway"
        )
        
        logger.info(f"创建会话: {session.id}")
        return session.id
    
    async def close_session(self, session_id: str) -> bool:
        """
        关闭会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        # 获取关联的代理
        agent_id = self.session_routes.get(session_id)
        if agent_id:
            # 释放代理
            await self._release_agent(agent_id)
            del self.session_routes[session_id]
        
        # 关闭会话
        success = await self.session_manager.close_session(session_id)
        
        if success:
            # 发送事件
            await self.event_loop.emit(
                EventType.SESSION_CLOSE,
                {"session_id": session_id},
                source="gateway"
            )
            logger.info(f"关闭会话: {session_id}")
        
        return success
    
    async def send_message(self, session_id: str, content: str,
                          role: str = "user",
                          metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        发送消息到会话
        
        Args:
            session_id: 会话 ID
            content: 消息内容
            role: 角色
            metadata: 元数据
            
        Returns:
            是否成功
        """
        # 添加消息到会话
        message = await self.session_manager.add_message(
            session_id, role, content, metadata
        )
        
        if not message:
            return False
        
        # 发送事件
        await self.event_loop.emit(
            EventType.SESSION_MESSAGE,
            {
                "session_id": session_id,
                "message_id": message.id,
                "role": role,
                "content": content
            },
            source="gateway"
        )
        
        self.stats["messages_processed"] += 1
        return True
    
    # ==================== 代理管理 ====================
    
    async def allocate_agent(self, session_id: str, role: str) -> Optional[str]:
        """
        为会话分配代理
        
        Args:
            session_id: 会话 ID
            role: 代理角色
            
        Returns:
            代理 ID 或 None
        """
        # 检查是否已有代理
        if session_id in self.session_routes:
            return self.session_routes[session_id]
        
        # 查找空闲代理
        agent_id = await self._find_idle_agent(role)
        
        if not agent_id:
            # 创建新代理
            agent_id = await self._create_agent(role, session_id)
        
        if agent_id:
            # 建立路由
            self.session_routes[session_id] = agent_id
            self.agent_sessions[agent_id] = session_id
            
            # 更新会话
            await self.session_manager.update_session(
                session_id,
                agent_id=agent_id,
                state=SessionState.ACTIVE
            )
            
            logger.info(f"为会话 {session_id} 分配代理 {agent_id} (角色: {role})")
        
        return agent_id
    
    async def _find_idle_agent(self, role: str) -> Optional[str]:
        """
        查找空闲代理
        
        Args:
            role: 代理角色
            
        Returns:
            代理 ID 或 None
        """
        for agent_id, agent in self.agent_pool.items():
            if agent.get("role") == role and agent.get("state") == "idle":
                return agent_id
        return None
    
    async def _create_agent(self, role: str, session_id: str) -> Optional[str]:
        """
        创建新代理
        
        Args:
            role: 代理角色
            session_id: 会话 ID
            
        Returns:
            代理 ID 或 None
        """
        # 检查并发限制
        if len(self.agent_pool) >= self.config.agents.max_concurrent:
            logger.warning(f"达到最大并发代理数: {self.config.agents.max_concurrent}")
            return None
        
        # 生成代理 ID
        import uuid
        agent_id = str(uuid.uuid4())
        
        # 创建代理数据
        agent_data = {
            "id": agent_id,
            "role": role,
            "state": "active",
            "session_id": session_id,
            "created_at": datetime.now()
        }
        
        # 保存到池
        self.agent_pool[agent_id] = agent_data
        
        # 保存到数据库
        await self.db.save_agent(
            agent_id=agent_id,
            role=role,
            state="active",
            session_id=session_id
        )
        
        # 发送事件
        await self.event_loop.emit(
            EventType.AGENT_CREATE,
            {"agent_id": agent_id, "role": role, "session_id": session_id},
            source="gateway"
        )
        
        logger.info(f"创建代理: {agent_id} (角色: {role})")
        return agent_id
    
    async def _release_agent(self, agent_id: str) -> None:
        """
        释放代理
        
        Args:
            agent_id: 代理 ID
        """
        if agent_id in self.agent_pool:
            agent = self.agent_pool[agent_id]
            agent["state"] = "idle"
            agent["session_id"] = None
            
            # 更新数据库
            await self.db.save_agent(
                agent_id=agent_id,
                role=agent["role"],
                state="idle",
                session_id=None
            )
            
            # 从会话映射中移除
            self.agent_sessions.pop(agent_id, None)
            
            logger.debug(f"释放代理: {agent_id}")
    
    async def _destroy_agent(self, agent_id: str) -> None:
        """
        销毁代理
        
        Args:
            agent_id: 代理 ID
        """
        if agent_id in self.agent_pool:
            # 从池中移除
            del self.agent_pool[agent_id]
            
            # 从映射中移除
            self.agent_sessions.pop(agent_id, None)
            
            # 从数据库删除
            await self.db.delete_agent(agent_id)
            
            # 发送事件
            await self.event_loop.emit(
                EventType.AGENT_DESTROY,
                {"agent_id": agent_id},
                source="gateway"
            )
            
            logger.info(f"销毁代理: {agent_id}")
    
    # ==================== 事件处理器 ====================
    
    async def _handle_session_create(self, event) -> None:
        """处理会话创建事件"""
        logger.debug(f"处理会话创建事件: {event.data}")
    
    async def _handle_session_close(self, event) -> None:
        """处理会话关闭事件"""
        logger.debug(f"处理会话关闭事件: {event.data}")
    
    async def _handle_session_message(self, event) -> None:
        """处理会话消息事件"""
        session_id = event.data.get("session_id")
        
        # 确保会话有代理
        if session_id not in self.session_routes:
            # 分配默认代理（architect）
            await self.allocate_agent(session_id, "architect")
    
    async def _handle_agent_create(self, event) -> None:
        """处理代理创建事件"""
        logger.debug(f"处理代理创建事件: {event.data}")
    
    async def _handle_agent_destroy(self, event) -> None:
        """处理代理销毁事件"""
        logger.debug(f"处理代理销毁事件: {event.data}")
    
    async def _handle_agent_response(self, event) -> None:
        """处理代理响应事件"""
        logger.debug(f"处理代理响应事件: {event.data}")
    
    async def _handle_task_complete(self, event) -> None:
        """处理任务完成事件"""
        self.stats["tasks_completed"] += 1
        logger.debug(f"处理任务完成事件: {event.data}")
    
    async def _handle_system_error(self, event) -> None:
        """处理系统错误事件"""
        self.stats["errors"] += 1
        logger.error(f"系统错误: {event.data}")
    
    # ==================== 统计和监控 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计数据
        """
        uptime = None
        if self.stats["start_time"]:
            uptime = (datetime.now() - self.stats["start_time"]).total_seconds()
        
        return {
            "running": self.running,
            "uptime_seconds": uptime,
            "sessions": self.session_manager.get_session_count(),
            "agents": len(self.agent_pool),
            "active_agents": sum(1 for a in self.agent_pool.values() if a["state"] == "active"),
            "messages_processed": self.stats["messages_processed"],
            "tasks_completed": self.stats["tasks_completed"],
            "errors": self.stats["errors"]
        }
    
    def __repr__(self) -> str:
        status = "运行中" if self.running else "已停止"
        return f"Gateway(status={status}, sessions={self.session_manager.get_session_count()}, agents={len(self.agent_pool)})"
