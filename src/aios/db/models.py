"""
AIOS v2 数据库模型

定义所有数据库表的模型结构。
使用 SQLAlchemy ORM。
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text, JSON,
    ForeignKey, Index, UniqueConstraint
)
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class SessionModel(Base):
    """会话模型"""
    __tablename__ = "sessions"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(100), nullable=False, index=True)
    state = Column(String(20), nullable=False, default="created")
    agent_id = Column(String(36), nullable=True, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    context = Column(JSON, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 关系
    messages = relationship("MessageModel", back_populates="session", cascade="all, delete-orphan")
    
    # 索引
    __table_args__ = (
        Index("idx_user_state", "user_id", "state"),
        Index("idx_updated_at", "updated_at"),
    )
    
    def __repr__(self):
        return f"<Session(id={self.id}, user_id={self.user_id}, state={self.state})>"


class MessageModel(Base):
    """消息模型"""
    __tablename__ = "messages"
    
    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.now, index=True)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 关系
    session = relationship("SessionModel", back_populates="messages")
    
    # 索引
    __table_args__ = (
        Index("idx_session_timestamp", "session_id", "timestamp"),
    )
    
    def __repr__(self):
        return f"<Message(id={self.id}, session_id={self.session_id}, role={self.role})>"


class AgentModel(Base):
    """代理模型"""
    __tablename__ = "agents"
    
    id = Column(String(36), primary_key=True)
    role = Column(String(50), nullable=False, index=True)
    state = Column(String(20), nullable=False, default="idle")
    session_id = Column(String(36), nullable=True, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    workspace_path = Column(String(500), nullable=True)
    config = Column(JSON, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_role_state", "role", "state"),
    )
    
    def __repr__(self):
        return f"<Agent(id={self.id}, role={self.role}, state={self.state})>"


class TaskModel(Base):
    """任务模型"""
    __tablename__ = "tasks"
    
    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), nullable=False, index=True)
    agent_id = Column(String(36), nullable=True, index=True)
    type = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False, default="pending", index=True)
    priority = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_session_status", "session_id", "status"),
        Index("idx_agent_status", "agent_id", "status"),
        Index("idx_status_priority", "status", "priority"),
    )
    
    def __repr__(self):
        return f"<Task(id={self.id}, type={self.type}, status={self.status})>"


class MemoryModel(Base):
    """记忆模型"""
    __tablename__ = "memories"
    
    id = Column(String(36), primary_key=True)
    session_id = Column(String(36), nullable=False, index=True)
    agent_id = Column(String(36), nullable=True, index=True)
    type = Column(String(50), nullable=False, index=True)  # short_term, long_term, episodic
    content = Column(Text, nullable=False)
    embedding_id = Column(String(100), nullable=True)  # 向量数据库中的 ID
    importance = Column(Float, nullable=False, default=0.5)
    access_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    last_accessed_at = Column(DateTime, nullable=False, default=datetime.now)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_session_type", "session_id", "type"),
        Index("idx_importance", "importance"),
        Index("idx_last_accessed", "last_accessed_at"),
    )
    
    def __repr__(self):
        return f"<Memory(id={self.id}, type={self.type}, importance={self.importance})>"


class SkillModel(Base):
    """技能模型"""
    __tablename__ = "skills"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    category = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=True)
    version = Column(String(20), nullable=False, default="1.0.0")
    source_path = Column(String(500), nullable=False)
    enabled = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    config = Column(JSON, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_category_enabled", "category", "enabled"),
    )
    
    def __repr__(self):
        return f"<Skill(id={self.id}, name={self.name}, category={self.category})>"


class HeartbeatModel(Base):
    """心跳记录模型"""
    __tablename__ = "heartbeats"
    
    id = Column(String(36), primary_key=True)
    agent_id = Column(String(36), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.now, index=True)
    status = Column(String(20), nullable=False)
    metrics = Column(JSON, nullable=True)
    checklist = Column(JSON, nullable=True)
    message = Column(Text, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_agent_timestamp", "agent_id", "timestamp"),
    )
    
    def __repr__(self):
        return f"<Heartbeat(id={self.id}, agent_id={self.agent_id}, status={self.status})>"


class MetricModel(Base):
    """指标模型"""
    __tablename__ = "metrics"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False, index=True)
    type = Column(String(20), nullable=False)  # counter, gauge, histogram
    value = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.now, index=True)
    labels = Column(JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_name_timestamp", "name", "timestamp"),
    )
    
    def __repr__(self):
        return f"<Metric(name={self.name}, value={self.value}, timestamp={self.timestamp})>"


class ConfigModel(Base):
    """配置模型（用于动态配置）"""
    __tablename__ = "configs"
    
    key = Column(String(100), primary_key=True)
    value = Column(JSON, nullable=False)
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f"<Config(key={self.key})>"


class EventLogModel(Base):
    """事件日志模型"""
    __tablename__ = "event_logs"
    
    id = Column(String(36), primary_key=True)
    event_type = Column(String(50), nullable=False, index=True)
    source = Column(String(100), nullable=True, index=True)
    timestamp = Column(DateTime, nullable=False, default=datetime.now, index=True)
    data = Column(JSON, nullable=True)
    
    # 索引
    __table_args__ = (
        Index("idx_type_timestamp", "event_type", "timestamp"),
        Index("idx_source_timestamp", "source", "timestamp"),
    )
    
    def __repr__(self):
        return f"<EventLog(id={self.id}, type={self.event_type}, timestamp={self.timestamp})>"
