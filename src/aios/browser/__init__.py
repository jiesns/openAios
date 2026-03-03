"""浏览器自动化模块

基于 Playwright 的浏览器控制功能，支持：
- 浏览器实例管理和会话复用
- 页面导航和元素交互
- 内容提取和截图生成
- JavaScript 执行
- 安全控制和审计日志
"""

from aios.browser.session import BrowserSession
from aios.browser.manager import BrowserSessionManager
from aios.browser.security import SecurityManager
from aios.browser.exceptions import (
    BrowserError,
    ElementNotFoundError,
    NavigationError,
    SecurityError,
    TimeoutError,
)

__all__ = [
    "BrowserSession",
    "BrowserSessionManager",
    "SecurityManager",
    "BrowserError",
    "ElementNotFoundError",
    "NavigationError",
    "SecurityError",
    "TimeoutError",
]

__version__ = "1.0.0"
