"""
Cron 任务数据模型
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class TaskStatus(str, Enum):
    """任务执行状态"""
    SUCCESS = "success"
    FAILURE = "failure"
    TIMEOUT = "timeout"
    RUNNING = "running"


@dataclass
class CronTask:
    """Cron 任务配置"""
    
    task_id: str                          # 唯一任务 ID
    schedule: str                         # Cron 表达式
    prompt: str                           # 任务提示
    name: Optional[str] = None            # 任务名称
    description: Optional[str] = None     # 任务描述
    timezone: str = "UTC"                 # 时区（IANA 标识符）
    enabled: bool = True                  # 是否启用
    max_retries: int = 0                  # 最大重试次数
    retry_delay: int = 60                 # 重试延迟（秒）
    timeout: int = 300                    # 执行超时（秒）
    notify_on_success: bool = False       # 成功时通知
    notify_on_failure: bool = True        # 失败时通知
    created_at: Optional[datetime] = None # 创建时间
    updated_at: Optional[datetime] = None # 更新时间
    
    def __post_init__(self):
        """初始化后处理"""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'task_id': self.task_id,
            'schedule': self.schedule,
            'prompt': self.prompt,
            'name': self.name,
            'description': self.description,
            'timezone': self.timezone,
            'enabled': self.enabled,
            'max_retries': self.max_retries,
            'retry_delay': self.retry_delay,
            'timeout': self.timeout,
            'notify_on_success': self.notify_on_success,
            'notify_on_failure': self.notify_on_failure,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CronTask':
        """从字典创建"""
        # 转换时间字段
        if 'created_at' in data and data['created_at']:
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'updated_at' in data and data['updated_at']:
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        
        return cls(**data)


@dataclass
class TaskExecutionResult:
    """任务执行结果"""
    
    task_id: str                          # 任务 ID
    execution_time: datetime              # 执行时间
    status: TaskStatus                    # 状态
    result: Optional[str] = None          # 执行结果
    error: Optional[str] = None           # 错误信息
    retry_count: int = 0                  # 重试次数
    duration: float = 0.0                 # 执行时长（秒）
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'task_id': self.task_id,
            'execution_time': self.execution_time.isoformat(),
            'status': self.status.value,
            'result': self.result,
            'error': self.error,
            'retry_count': self.retry_count,
            'duration': self.duration,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TaskExecutionResult':
        """从字典创建"""
        data['execution_time'] = datetime.fromisoformat(data['execution_time'])
        data['status'] = TaskStatus(data['status'])
        return cls(**data)
