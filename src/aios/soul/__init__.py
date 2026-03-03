"""
AIOS v2 - SOUL 动态个性系统

通过 Markdown 文件定义代理的个性，系统在运行时动态加载并注入到系统提示中。
"""

from .models import (
    Soul,
    SoulIdentity,
    CommunicationStyle,
    ExampleDialogue,
    ValidationResult,
    SoulConfig,
)
from .loader import SoulLoader
from .validator import SoulValidator
from .cache import SoulCache
from .watcher import FileWatcher
from .system import SoulSystem

__all__ = [
    "Soul",
    "SoulIdentity",
    "CommunicationStyle",
    "ExampleDialogue",
    "ValidationResult",
    "SoulConfig",
    "SoulLoader",
    "SoulValidator",
    "SoulCache",
    "FileWatcher",
    "SoulSystem",
]
