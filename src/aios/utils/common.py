"""
通用工具函数

提供常用的工具函数，减少代码重复。
"""

import logging
from typing import Callable, Any, Optional, Dict
from functools import wraps
import asyncio

logger = logging.getLogger(__name__)


async def safe_async_call(
    func: Callable,
    *args,
    error_message: str = "异步调用失败",
    default_return: Any = None,
    **kwargs
) -> Any:
    """
    安全执行异步函数调用
    
    Args:
        func: 异步函数
        *args: 位置参数
        error_message: 错误消息
        default_return: 失败时的默认返回值
        **kwargs: 关键字参数
    
    Returns:
        函数返回值，失败时返回 default_return
    
    Example:
        >>> result = await safe_async_call(some_async_func, arg1, arg2)
    """
    try:
        return await func(*args, **kwargs)
    except Exception as e:
        logger.error(f"{error_message}: {e}", exc_info=True)
        return default_return


def safe_call(
    func: Callable,
    *args,
    error_message: str = "调用失败",
    default_return: Any = None,
    **kwargs
) -> Any:
    """
    安全执行函数调用
    
    Args:
        func: 函数
        *args: 位置参数
        error_message: 错误消息
        default_return: 失败时的默认返回值
        **kwargs: 关键字参数
    
    Returns:
        函数返回值，失败时返回 default_return
    
    Example:
        >>> result = safe_call(some_func, arg1, arg2)
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f"{error_message}: {e}", exc_info=True)
        return default_return


def validate_config(config: Dict, required_keys: list, config_name: str = "配置") -> bool:
    """
    验证配置是否包含所有必需的键
    
    Args:
        config: 配置字典
        required_keys: 必需的键列表
        config_name: 配置名称（用于错误消息）
    
    Returns:
        是否验证通过
    
    Example:
        >>> if validate_config(config, ['api_key', 'model']):
        >>>     # 配置有效
        >>>     pass
    """
    missing_keys = [key for key in required_keys if key not in config]
    
    if missing_keys:
        logger.error(f"{config_name}缺少必需的键: {', '.join(missing_keys)}")
        return False
    
    return True


def retry_on_exception(
    max_retries: int = 3,
    delay: float = 1.0,
    exceptions: tuple = (Exception,)
):
    """
    装饰器：失败时重试
    
    Args:
        max_retries: 最大重试次数
        delay: 重试延迟（秒）
        exceptions: 需要重试的异常类型
    
    Example:
        >>> @retry_on_exception(max_retries=3, delay=1.0)
        >>> def unstable_function():
        >>>     # 可能失败的操作
        >>>     pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries - 1:
                        logger.warning(f"函数 {func.__name__} 失败，重试 {attempt + 1}/{max_retries}: {e}")
                        import time
                        time.sleep(delay)
                    else:
                        logger.error(f"函数 {func.__name__} 失败，已达最大重试次数: {e}")
                        raise
        return wrapper
    return decorator


def async_retry_on_exception(
    max_retries: int = 3,
    delay: float = 1.0,
    exceptions: tuple = (Exception,)
):
    """
    装饰器：异步函数失败时重试
    
    Args:
        max_retries: 最大重试次数
        delay: 重试延迟（秒）
        exceptions: 需要重试的异常类型
    
    Example:
        >>> @async_retry_on_exception(max_retries=3, delay=1.0)
        >>> async def unstable_async_function():
        >>>     # 可能失败的异步操作
        >>>     pass
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries - 1:
                        logger.warning(f"异步函数 {func.__name__} 失败，重试 {attempt + 1}/{max_retries}: {e}")
                        await asyncio.sleep(delay)
                    else:
                        logger.error(f"异步函数 {func.__name__} 失败，已达最大重试次数: {e}")
                        raise
        return wrapper
    return decorator


def ensure_dir(path) -> None:
    """
    确保目录存在
    
    Args:
        path: 目录路径（Path 对象或字符串）
    
    Example:
        >>> ensure_dir(Path("data/logs"))
    """
    from pathlib import Path
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)


def read_file_safe(file_path, default: str = "", encoding: str = "utf-8") -> str:
    """
    安全读取文件
    
    Args:
        file_path: 文件路径
        default: 文件不存在时的默认值
        encoding: 文件编码
    
    Returns:
        文件内容，失败时返回 default
    
    Example:
        >>> content = read_file_safe("config.txt", default="")
    """
    from pathlib import Path
    try:
        return Path(file_path).read_text(encoding=encoding)
    except FileNotFoundError:
        logger.debug(f"文件不存在: {file_path}")
        return default
    except Exception as e:
        logger.error(f"读取文件失败 {file_path}: {e}")
        return default


def write_file_safe(file_path, content: str, encoding: str = "utf-8") -> bool:
    """
    安全写入文件
    
    Args:
        file_path: 文件路径
        content: 文件内容
        encoding: 文件编码
    
    Returns:
        是否写入成功
    
    Example:
        >>> success = write_file_safe("output.txt", "Hello, World!")
    """
    from pathlib import Path
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding=encoding)
        return True
    except Exception as e:
        logger.error(f"写入文件失败 {file_path}: {e}")
        return False


def parse_bool(value: Any, default: bool = False) -> bool:
    """
    解析布尔值
    
    Args:
        value: 要解析的值
        default: 默认值
    
    Returns:
        布尔值
    
    Example:
        >>> parse_bool("true")  # True
        >>> parse_bool("yes")   # True
        >>> parse_bool("1")     # True
        >>> parse_bool("false") # False
    """
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        value = value.lower().strip()
        if value in ('true', 'yes', '1', 'on', 'enabled'):
            return True
        if value in ('false', 'no', '0', 'off', 'disabled'):
            return False
    
    return default


def truncate_string(s: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断字符串
    
    Args:
        s: 字符串
        max_length: 最大长度
        suffix: 后缀
    
    Returns:
        截断后的字符串
    
    Example:
        >>> truncate_string("很长的字符串...", max_length=10)
        "很长的字符串..."
    """
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix
