"""
聊天模块

提供多平台聊天功能，包括：
- 多平台管理器
- 智能代理
- 会话管理
"""

from .multi_platform_manager import MultiPlatformManager
from .smart_agent import SmartAgent

__all__ = [
    'MultiPlatformManager',
    'SmartAgent',
]
