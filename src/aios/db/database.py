"""
AIOS v2 数据库访问层

提供统一的数据库操作接口。
支持 SQLite 和异步操作。
"""

import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime
from contextlib import asynccontextmanager

from sqlalchemy import create_engine, select, update, delete, and_, or_
from sqlalchemy.orm import sessionmaker, Session as DBSession
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from .models import (
    Base, SessionModel, MessageModel, AgentModel, TaskModel,
    MemoryModel, SkillModel, HeartbeatModel, MetricModel,
    ConfigModel, EventLogModel
)


logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    数据库管理器
    
    提供统一的数据库访问接口，支持异步操作。
    """
    
    def __init__(self, db_path: str = "./data/aios.db", echo: bool = False):
        """
        初始化数据库管理器
        
        Args:
            db_path: 数据库文件路径
            echo: 是否输出 SQL 语句
        """
        self.db_path = db_path
        self.echo = echo
        
        # 确保数据目录存在
        db_file = Path(db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 创建引擎
        self.engine = create_engine(
            f"sqlite:///{db_path}",
            echo=echo,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool
        )
        
        # 创建会话工厂
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # 初始化数据库
        self._init_db()
    
    def _init_db(self) -> None:
        """初始化数据库表"""
        Base.metadata.create_all(bind=self.engine)
        logger.info(f"数据库初始化完成: {self.db_path}")
    
    @asynccontextmanager
    async def get_session(self):
        """
        获取数据库会话（异步上下文管理器）
        
        Yields:
            数据库会话
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            session.close()
    
    # ==================== 会话操作 ====================
    
    async def save_session(self, session_data: Any) -> bool:
        """
        保存会话
        
        Args:
            session_data: 会话数据对象
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                # 检查是否已存在
                existing = db.query(SessionModel).filter(
                    SessionModel.id == session_data.id
                ).first()
                
                if existing:
                    # 更新
                    existing.state = session_data.state.value
                    existing.agent_id = session_data.agent_id
                    existing.updated_at = session_data.updated_at
                    existing.context = session_data.context
                    existing.meta_data = session_data.metadata
                else:
                    # 创建
                    model = SessionModel(
                        id=session_data.id,
                        user_id=session_data.user_id,
                        state=session_data.state.value,
                        agent_id=session_data.agent_id,
                        created_at=session_data.created_at,
                        updated_at=session_data.updated_at,
                        context=session_data.context,
                        meta_data=session_data.metadata
                    )
                    db.add(model)
            
            return True
        except Exception as e:
            logger.error(f"保存会话失败: {e}")
            return False
    
    async def load_session(self, session_id: str) -> Optional[Any]:
        """
        加载会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            会话数据对象或 None
        """
        try:
            async with self.get_session() as db:
                model = db.query(SessionModel).filter(
                    SessionModel.id == session_id
                ).first()
                
                if not model:
                    return None
                
                # 转换为数据对象
                from aios.core.session_manager import Session, SessionState
                return Session(
                    id=model.id,
                    user_id=model.user_id,
                    state=SessionState(model.state),
                    created_at=model.created_at,
                    updated_at=model.updated_at,
                    agent_id=model.agent_id,
                    context=model.context or {},
                    metadata=model.meta_data or {}
                )
        except Exception as e:
            logger.error(f"加载会话失败: {e}")
            return None
    
    async def delete_session(self, session_id: str) -> bool:
        """
        删除会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                db.query(SessionModel).filter(
                    SessionModel.id == session_id
                ).delete()
            return True
        except Exception as e:
            logger.error(f"删除会话失败: {e}")
            return False
    
    # ==================== 消息操作 ====================
    
    async def save_message(self, message_data: Any) -> bool:
        """
        保存消息
        
        Args:
            message_data: 消息数据对象
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                model = MessageModel(
                    id=message_data.id,
                    session_id=message_data.session_id,
                    role=message_data.role,
                    content=message_data.content,
                    timestamp=message_data.timestamp,
                    meta_data=message_data.metadata
                )
                db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存消息失败: {e}")
            return False
    
    async def load_messages(self, session_id: str, 
                          limit: Optional[int] = None,
                          offset: int = 0) -> List[Any]:
        """
        加载会话消息
        
        Args:
            session_id: 会话 ID
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            消息列表
        """
        try:
            async with self.get_session() as db:
                query = db.query(MessageModel).filter(
                    MessageModel.session_id == session_id
                ).order_by(MessageModel.timestamp)
                
                if limit:
                    query = query.limit(limit).offset(offset)
                
                models = query.all()
                
                # 转换为数据对象
                from aios.core.session_manager import Message
                return [
                    Message(
                        id=m.id,
                        session_id=m.session_id,
                        role=m.role,
                        content=m.content,
                        timestamp=m.timestamp,
                        metadata=m.meta_data or {}
                    )
                    for m in models
                ]
        except Exception as e:
            logger.error(f"加载消息失败: {e}")
            return []
    
    # ==================== 代理操作 ====================
    
    async def save_agent(self, agent_id: str, role: str, state: str,
                        session_id: Optional[str] = None,
                        workspace_path: Optional[str] = None,
                        config: Optional[Dict] = None,
                        metadata: Optional[Dict] = None) -> bool:
        """
        保存代理
        
        Args:
            agent_id: 代理 ID
            role: 角色
            state: 状态
            session_id: 会话 ID
            workspace_path: 工作空间路径
            config: 配置
            metadata: 元数据
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                existing = db.query(AgentModel).filter(
                    AgentModel.id == agent_id
                ).first()
                
                if existing:
                    existing.state = state
                    existing.session_id = session_id
                    existing.updated_at = datetime.now()
                    if workspace_path:
                        existing.workspace_path = workspace_path
                    if config:
                        existing.config = config
                    if metadata:
                        existing.meta_data = metadata
                else:
                    model = AgentModel(
                        id=agent_id,
                        role=role,
                        state=state,
                        session_id=session_id,
                        workspace_path=workspace_path,
                        config=config,
                        meta_data=metadata
                    )
                    db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存代理失败: {e}")
            return False
    
    async def load_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        加载代理
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            代理数据或 None
        """
        try:
            async with self.get_session() as db:
                model = db.query(AgentModel).filter(
                    AgentModel.id == agent_id
                ).first()
                
                if not model:
                    return None
                
                return {
                    "id": model.id,
                    "role": model.role,
                    "state": model.state,
                    "session_id": model.session_id,
                    "workspace_path": model.workspace_path,
                    "config": model.config or {},
                    "metadata": model.meta_data or {},
                    "created_at": model.created_at,
                    "updated_at": model.updated_at
                }
        except Exception as e:
            logger.error(f"加载代理失败: {e}")
            return None
    
    async def delete_agent(self, agent_id: str) -> bool:
        """
        删除代理
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                db.query(AgentModel).filter(
                    AgentModel.id == agent_id
                ).delete()
            return True
        except Exception as e:
            logger.error(f"删除代理失败: {e}")
            return False
    
    # ==================== 任务操作 ====================
    
    async def save_task(self, task_data: Dict[str, Any]) -> bool:
        """
        保存任务
        
        Args:
            task_data: 任务数据
            
        Returns:
            是否成功
        """
        try:
            async with self.get_session() as db:
                existing = db.query(TaskModel).filter(
                    TaskModel.id == task_data["id"]
                ).first()
                
                if existing:
                    for key, value in task_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                else:
                    model = TaskModel(**task_data)
                    db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存任务失败: {e}")
            return False
    
    async def load_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        加载任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            任务数据或 None
        """
        try:
            async with self.get_session() as db:
                model = db.query(TaskModel).filter(
                    TaskModel.id == task_id
                ).first()
                
                if not model:
                    return None
                
                return {
                    "id": model.id,
                    "session_id": model.session_id,
                    "agent_id": model.agent_id,
                    "type": model.type,
                    "status": model.status,
                    "priority": model.priority,
                    "created_at": model.created_at,
                    "started_at": model.started_at,
                    "completed_at": model.completed_at,
                    "input_data": model.input_data or {},
                    "output_data": model.output_data or {},
                    "error": model.error,
                    "metadata": model.meta_data or {}
                }
        except Exception as e:
            logger.error(f"加载任务失败: {e}")
            return None
    
    async def query_tasks(self, session_id: Optional[str] = None,
                         agent_id: Optional[str] = None,
                         status: Optional[str] = None,
                         limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        查询任务
        
        Args:
            session_id: 会话 ID
            agent_id: 代理 ID
            status: 状态
            limit: 限制数量
            
        Returns:
            任务列表
        """
        try:
            async with self.get_session() as db:
                query = db.query(TaskModel)
                
                if session_id:
                    query = query.filter(TaskModel.session_id == session_id)
                if agent_id:
                    query = query.filter(TaskModel.agent_id == agent_id)
                if status:
                    query = query.filter(TaskModel.status == status)
                
                query = query.order_by(TaskModel.priority.desc(), TaskModel.created_at)
                
                if limit:
                    query = query.limit(limit)
                
                models = query.all()
                
                return [
                    {
                        "id": m.id,
                        "session_id": m.session_id,
                        "agent_id": m.agent_id,
                        "type": m.type,
                        "status": m.status,
                        "priority": m.priority,
                        "created_at": m.created_at,
                        "started_at": m.started_at,
                        "completed_at": m.completed_at,
                        "input_data": m.input_data or {},
                        "output_data": m.output_data or {},
                        "error": m.error,
                        "metadata": m.meta_data or {}
                    }
                    for m in models
                ]
        except Exception as e:
            logger.error(f"查询任务失败: {e}")
            return []
    
    # ==================== 记忆操作 ====================
    
    async def save_memory(self, memory_data: Dict[str, Any]) -> bool:
        """保存记忆"""
        try:
            async with self.get_session() as db:
                model = MemoryModel(**memory_data)
                db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存记忆失败: {e}")
            return False
    
    async def query_memories(self, session_id: Optional[str] = None,
                           memory_type: Optional[str] = None,
                           limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """查询记忆"""
        try:
            async with self.get_session() as db:
                query = db.query(MemoryModel)
                
                if session_id:
                    query = query.filter(MemoryModel.session_id == session_id)
                if memory_type:
                    query = query.filter(MemoryModel.type == memory_type)
                
                query = query.order_by(MemoryModel.importance.desc())
                
                if limit:
                    query = query.limit(limit)
                
                models = query.all()
                
                return [
                    {
                        "id": m.id,
                        "session_id": m.session_id,
                        "agent_id": m.agent_id,
                        "type": m.type,
                        "content": m.content,
                        "embedding_id": m.embedding_id,
                        "importance": m.importance,
                        "access_count": m.access_count,
                        "created_at": m.created_at,
                        "last_accessed_at": m.last_accessed_at,
                        "metadata": m.meta_data or {}
                    }
                    for m in models
                ]
        except Exception as e:
            logger.error(f"查询记忆失败: {e}")
            return []
    
    # ==================== 技能操作 ====================
    
    async def save_skill(self, skill_data: Dict[str, Any]) -> bool:
        """保存技能"""
        try:
            async with self.get_session() as db:
                existing = db.query(SkillModel).filter(
                    SkillModel.name == skill_data["name"]
                ).first()
                
                if existing:
                    for key, value in skill_data.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.updated_at = datetime.now()
                else:
                    model = SkillModel(**skill_data)
                    db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存技能失败: {e}")
            return False
    
    async def query_skills(self, category: Optional[str] = None,
                          enabled: Optional[bool] = None) -> List[Dict[str, Any]]:
        """查询技能"""
        try:
            async with self.get_session() as db:
                query = db.query(SkillModel)
                
                if category:
                    query = query.filter(SkillModel.category == category)
                if enabled is not None:
                    query = query.filter(SkillModel.enabled == enabled)
                
                models = query.all()
                
                return [
                    {
                        "id": m.id,
                        "name": m.name,
                        "category": m.category,
                        "description": m.description,
                        "version": m.version,
                        "source_path": m.source_path,
                        "enabled": m.enabled,
                        "config": m.config or {},
                        "metadata": m.meta_data or {}
                    }
                    for m in models
                ]
        except Exception as e:
            logger.error(f"查询技能失败: {e}")
            return []
    
    # ==================== 心跳操作 ====================
    
    async def save_heartbeat(self, heartbeat_data: Dict[str, Any]) -> bool:
        """保存心跳"""
        try:
            async with self.get_session() as db:
                model = HeartbeatModel(**heartbeat_data)
                db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存心跳失败: {e}")
            return False
    
    # ==================== 指标操作 ====================
    
    async def save_metric(self, metric_data: Dict[str, Any]) -> bool:
        """保存指标"""
        try:
            async with self.get_session() as db:
                model = MetricModel(**metric_data)
                db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存指标失败: {e}")
            return False
    
    # ==================== 事件日志操作 ====================
    
    async def save_event_log(self, event_data: Dict[str, Any]) -> bool:
        """保存事件日志"""
        try:
            async with self.get_session() as db:
                model = EventLogModel(**event_data)
                db.add(model)
            return True
        except Exception as e:
            logger.error(f"保存事件日志失败: {e}")
            return False
    
    # ==================== 工具方法 ====================
    
    async def cleanup_old_data(self, days: int = 30) -> Dict[str, int]:
        """
        清理旧数据
        
        Args:
            days: 保留天数
            
        Returns:
            清理统计
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        stats = {}
        
        try:
            async with self.get_session() as db:
                # 清理旧消息
                deleted = db.query(MessageModel).filter(
                    MessageModel.timestamp < cutoff_date
                ).delete()
                stats["messages"] = deleted
                
                # 清理旧事件日志
                deleted = db.query(EventLogModel).filter(
                    EventLogModel.timestamp < cutoff_date
                ).delete()
                stats["event_logs"] = deleted
                
                # 清理旧指标
                deleted = db.query(MetricModel).filter(
                    MetricModel.timestamp < cutoff_date
                ).delete()
                stats["metrics"] = deleted
            
            logger.info(f"清理旧数据完成: {stats}")
            return stats
        except Exception as e:
            logger.error(f"清理旧数据失败: {e}")
            return {}
    
    def close(self) -> None:
        """关闭数据库连接"""
        self.engine.dispose()
        logger.info("数据库连接已关闭")


from datetime import timedelta
