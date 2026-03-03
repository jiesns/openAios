"""
DM 配对安全机制

提供访问控制功能，防止陌生用户滥用代理。
"""

from .system import PairingSystem
from .middleware import PairingMiddleware
from .models import PairingRequest
from .templates import MessageTemplates
from .cleanup_task import PairingCleanupTask, start_cleanup_task

__all__ = [
    "PairingSystem",
    "PairingMiddleware",
    "PairingRequest",
    "MessageTemplates",
    "PairingCleanupTask",
    "start_cleanup_task",
]
