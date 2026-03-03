"""
适配器系统

提供统一的多平台通讯接口。
"""

from .base import BaseAdapter, AdapterMessage
from .manager import AdapterManager
from .http_adapter import HTTPAdapter
from .message_sync import MessageSyncManager, SyncRule, SyncMode

# 可选的平台适配器
try:
    from .telegram_adapter import TelegramAdapter
except ImportError:
    TelegramAdapter = None

try:
    from .discord_adapter import DiscordAdapter
except ImportError:
    DiscordAdapter = None

try:
    from .wechat_adapter import WeChatAdapter
except ImportError:
    WeChatAdapter = None

try:
    from .slack_adapter import SlackAdapter
except ImportError:
    SlackAdapter = None

try:
    from .whatsapp_adapter import WhatsAppAdapter
except ImportError:
    WhatsAppAdapter = None

try:
    from .dingtalk_adapter import DingTalkAdapter
except ImportError:
    DingTalkAdapter = None

try:
    from .feishu_adapter import FeishuAdapter
except ImportError:
    FeishuAdapter = None

__all__ = [
    'BaseAdapter',
    'AdapterMessage',
    'AdapterManager',
    'HTTPAdapter',
    'TelegramAdapter',
    'DiscordAdapter',
    'WeChatAdapter',
    'SlackAdapter',
    'WhatsAppAdapter',
    'DingTalkAdapter',
    'FeishuAdapter',
    'MessageSyncManager',
    'SyncRule',
    'SyncMode',
]
