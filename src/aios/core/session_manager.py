"""
AIOS v2 会话管理模块

管理用户会话的生命周期、状态和消息路由。
支持多会话并发和会话持久化。
"""

import asyncio
import logging
import uuid
from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


logger = logging.getLogger(__name__)


class SessionState(Enum):
    """会话状态枚举"""
    CREATED = "created"      # 已创建
    ACTIVE = "active"        # 活跃
    IDLE = "idle"           # 空闲
    PAUSED = "paused"       # 暂停
    CLOSED = "closed"       # 已关闭


@dataclass
class Message:
    """消息数据类"""
    id: str
    session_id: str
    role: str  # user, assistant, system
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


@dataclass
class Session:
    """会话数据类"""
    id: str
    user_id: str
    state: SessionState
    created_at: datetime
    updated_at: datetime
    agent_id: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    token_count: int = 0  # 新增：token 计数
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "state": self.state.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "agent_id": self.agent_id,
            "context": self.context,
            "metadata": self.metadata,
            "token_count": self.token_count
        }


class SessionManager:
    """
    会话管理器
    
    负责会话的创建、更新、查询和销毁。
    管理会话状态和消息历史。
    """
    
    def __init__(self, db_manager=None):
        """
        初始化会话管理器
        
        Args:
            db_manager: 数据库管理器实例
        """
        self._sessions: Dict[str, Session] = {}
        self._messages: Dict[str, List[Message]] = {}  # session_id -> messages
        self._user_sessions: Dict[str, Set[str]] = {}  # user_id -> session_ids
        self._db = db_manager
        self._lock = asyncio.Lock()
    
    async def create_session(self, user_id: str, 
                           metadata: Optional[Dict[str, Any]] = None) -> Session:
        """
        创建新会话
        
        Args:
            user_id: 用户 ID
            metadata: 会话元数据
            
        Returns:
            会话对象
        """
        async with self._lock:
            session_id = str(uuid.uuid4())
            now = datetime.now()
            
            session = Session(
                id=session_id,
                user_id=user_id,
                state=SessionState.CREATED,
                created_at=now,
                updated_at=now,
                metadata=metadata or {}
            )
            
            # 保存到内存
            self._sessions[session_id] = session
            self._messages[session_id] = []
            
            # 更新用户会话索引
            if user_id not in self._user_sessions:
                self._user_sessions[user_id] = set()
            self._user_sessions[user_id].add(session_id)
            
            # 持久化到数据库
            if self._db:
                await self._db.save_session(session)
            
            logger.info(f"创建会话: {session_id} for user {user_id}")
            return session
    
    async def get_session(self, session_id: str) -> Optional[Session]:
        """
        获取会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            会话对象或 None
        """
        session = self._sessions.get(session_id)
        
        # 如果内存中没有，尝试从数据库加载
        if session is None and self._db:
            session = await self._db.load_session(session_id)
            if session:
                self._sessions[session_id] = session
        
        return session
    
    async def update_session(self, session_id: str, 
                           state: Optional[SessionState] = None,
                           agent_id: Optional[str] = None,
                           context: Optional[Dict[str, Any]] = None,
                           metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        更新会话
        
        Args:
            session_id: 会话 ID
            state: 新状态
            agent_id: 代理 ID
            context: 上下文数据
            metadata: 元数据
            
        Returns:
            是否成功
        """
        async with self._lock:
            session = await self.get_session(session_id)
            if not session:
                logger.warning(f"会话不存在: {session_id}")
                return False
            
            # 更新字段
            if state is not None:
                session.state = state
            if agent_id is not None:
                session.agent_id = agent_id
            if context is not None:
                session.context.update(context)
            if metadata is not None:
                session.metadata.update(metadata)
            
            session.updated_at = datetime.now()
            
            # 持久化
            if self._db:
                await self._db.save_session(session)
            
            logger.debug(f"更新会话: {session_id}")
            return True
    
    async def close_session(self, session_id: str) -> bool:
        """
        关闭会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        async with self._lock:
            session = await self.get_session(session_id)
            if not session:
                logger.warning(f"会话不存在: {session_id}")
                return False
            
            # 更新状态
            session.state = SessionState.CLOSED
            session.updated_at = datetime.now()
            
            # 持久化
            if self._db:
                await self._db.save_session(session)
            
            # 从用户会话索引中移除
            if session.user_id in self._user_sessions:
                self._user_sessions[session.user_id].discard(session_id)
            
            logger.info(f"关闭会话: {session_id}")
            return True
    
    async def delete_session(self, session_id: str) -> bool:
        """
        删除会话（包括所有消息）
        
        Args:
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        async with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                logger.warning(f"会话不存在: {session_id}")
                return False
            
            # 从内存中删除
            del self._sessions[session_id]
            self._messages.pop(session_id, None)
            
            # 从用户会话索引中移除
            if session.user_id in self._user_sessions:
                self._user_sessions[session.user_id].discard(session_id)
            
            # 从数据库删除
            if self._db:
                await self._db.delete_session(session_id)
            
            logger.info(f"删除会话: {session_id}")
            return True
    
    async def add_message(self, session_id: str, role: str, content: str,
                         metadata: Optional[Dict[str, Any]] = None) -> Optional[Message]:
        """
        添加消息到会话
        
        Args:
            session_id: 会话 ID
            role: 角色（user, assistant, system）
            content: 消息内容
            metadata: 消息元数据
            
        Returns:
            消息对象或 None
        """
        session = await self.get_session(session_id)
        if not session:
            logger.warning(f"会话不存在: {session_id}")
            return None
        
        message = Message(
            id=str(uuid.uuid4()),
            session_id=session_id,
            role=role,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        # 保存到内存
        if session_id not in self._messages:
            self._messages[session_id] = []
        self._messages[session_id].append(message)
        
        # 更新会话时间
        await self.update_session(session_id)
        
        # 持久化
        if self._db:
            await self._db.save_message(message)
        
        logger.debug(f"添加消息到会话 {session_id}: {role}")
        return message
    
    async def get_messages(self, session_id: str, 
                          limit: Optional[int] = None,
                          offset: int = 0) -> List[Message]:
        """
        获取会话消息
        
        Args:
            session_id: 会话 ID
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            消息列表
        """
        messages = self._messages.get(session_id, [])
        
        # 如果内存中没有，尝试从数据库加载
        if not messages and self._db:
            messages = await self._db.load_messages(session_id)
            self._messages[session_id] = messages
        
        # 应用分页
        if limit:
            return messages[offset:offset + limit]
        return messages[offset:]
    
    async def get_user_sessions(self, user_id: str, 
                               state: Optional[SessionState] = None) -> List[Session]:
        """
        获取用户的所有会话
        
        Args:
            user_id: 用户 ID
            state: 过滤状态
            
        Returns:
            会话列表
        """
        session_ids = self._user_sessions.get(user_id, set())
        sessions = []
        
        for session_id in session_ids:
            session = await self.get_session(session_id)
            if session:
                if state is None or session.state == state:
                    sessions.append(session)
        
        # 按更新时间排序
        sessions.sort(key=lambda s: s.updated_at, reverse=True)
        return sessions
    
    async def get_active_sessions(self) -> List[Session]:
        """
        获取所有活跃会话
        
        Returns:
            会话列表
        """
        sessions = []
        for session in self._sessions.values():
            if session.state == SessionState.ACTIVE:
                sessions.append(session)
        return sessions
    
    async def cleanup_idle_sessions(self, idle_timeout: int = 3600) -> int:
        """
        清理空闲会话
        
        Args:
            idle_timeout: 空闲超时时间（秒）
            
        Returns:
            清理的会话数量
        """
        now = datetime.now()
        cleaned = 0
        
        for session_id, session in list(self._sessions.items()):
            if session.state == SessionState.IDLE:
                idle_time = (now - session.updated_at).total_seconds()
                if idle_time > idle_timeout:
                    await self.close_session(session_id)
                    cleaned += 1
        
        if cleaned > 0:
            logger.info(f"清理了 {cleaned} 个空闲会话")
        
        return cleaned
    
    def get_session_count(self) -> int:
        """
        获取会话总数
        
        Returns:
            会话数量
        """
        return len(self._sessions)
    
    def get_user_count(self) -> int:
        """
        获取用户总数
        
        Returns:
            用户数量
        """
        return len(self._user_sessions)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计数据
        """
        total_sessions = len(self._sessions)
        total_users = len(self._user_sessions)
        
        # 按状态统计
        state_counts = {}
        for session in self._sessions.values():
            state = session.state.value
            state_counts[state] = state_counts.get(state, 0) + 1
        
        # 消息统计
        total_messages = sum(len(msgs) for msgs in self._messages.values())
        
        return {
            "total_sessions": total_sessions,
            "total_users": total_users,
            "state_counts": state_counts,
            "total_messages": total_messages,
            "active_sessions": state_counts.get("active", 0)
        }
    
    def __repr__(self) -> str:
        return f"SessionManager(sessions={len(self._sessions)}, users={len(self._user_sessions)})"

    async def update_token_count(self, session_id: str, token_delta: int) -> bool:
        """
        更新会话 token 计数
        
        Args:
            session_id: 会话 ID
            token_delta: token 变化量（可以是负数）
            
        Returns:
            是否成功
        """
        async with self._lock:
            session = await self.get_session(session_id)
            if not session:
                logger.warning(f"会话不存在: {session_id}")
                return False
            
            session.token_count += token_delta
            session.token_count = max(0, session.token_count)  # 确保非负
            session.updated_at = datetime.now()
            
            # 持久化
            if self._db:
                await self._db.save_session(session)
            
            logger.debug(f"更新会话 token 计数: {session_id}, delta={token_delta}, total={session.token_count}")
            return True
    
    async def get_token_count(self, session_id: str) -> int:
        """
        获取会话 token 计数
        
        Args:
            session_id: 会话 ID
            
        Returns:
            token 数量
        """
        session = await self.get_session(session_id)
        if not session:
            return 0
        return session.token_count
    
    async def reset_token_count(self, session_id: str) -> bool:
        """
        重置会话 token 计数
        
        Args:
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        return await self.update_token_count(session_id, -await self.get_token_count(session_id))
