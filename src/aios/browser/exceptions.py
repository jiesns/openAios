"""浏览器自动化异常类"""


class BrowserError(Exception):
    """浏览器操作基础异常"""
    pass


class ElementNotFoundError(BrowserError):
    """元素未找到异常"""
    pass


class NavigationError(BrowserError):
    """导航失败异常"""
    pass


class SecurityError(BrowserError):
    """安全检查失败异常"""
    pass


class TimeoutError(BrowserError):
    """操作超时异常"""
    pass


class SessionError(BrowserError):
    """会话错误异常"""
    pass


class ResourceLimitError(BrowserError):
    """资源限制异常"""
    pass
