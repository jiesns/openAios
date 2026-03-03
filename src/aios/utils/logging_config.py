"""
日志配置

统一的日志配置和工具函数。
"""

import logging
import sys
from pathlib import Path
from typing import Optional


# 日志级别映射
LOG_LEVELS = {
    'DEBUG': logging.DEBUG,
    'INFO': logging.INFO,
    'WARNING': logging.WARNING,
    'ERROR': logging.ERROR,
    'CRITICAL': logging.CRITICAL,
}


def setup_logging(
    level: str = 'INFO',
    log_file: Optional[Path] = None,
    format_string: Optional[str] = None
) -> None:
    """
    配置日志系统
    
    Args:
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径（可选）
        format_string: 日志格式字符串（可选）
    
    Example:
        >>> setup_logging('DEBUG', Path('logs/app.log'))
    """
    # 默认格式
    if format_string is None:
        format_string = '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    
    # 获取日志级别
    log_level = LOG_LEVELS.get(level.upper(), logging.INFO)
    
    # 配置处理器
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        # 确保日志目录存在
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding='utf-8'))
    
    # 配置根日志记录器
    logging.basicConfig(
        level=log_level,
        format=format_string,
        handlers=handlers,
        force=True  # 强制重新配置
    )
    
    # 设置第三方库的日志级别
    _configure_third_party_loggers(log_level)


def _configure_third_party_loggers(level: int) -> None:
    """配置第三方库的日志级别"""
    # 降低第三方库的日志级别，避免过多输出
    third_party_loggers = [
        'urllib3',
        'aiohttp',
        'asyncio',
        'telegram',
        'discord',
        'httpx',
        'httpcore',
    ]
    
    for logger_name in third_party_loggers:
        logger = logging.getLogger(logger_name)
        # 第三方库使用 WARNING 级别
        logger.setLevel(max(level, logging.WARNING))


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称（通常使用 __name__）
        level: 日志级别（可选，如果不指定则使用根日志级别）
    
    Returns:
        配置好的日志记录器
    
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("这是一条信息")
    """
    logger = logging.getLogger(name)
    
    if level:
        log_level = LOG_LEVELS.get(level.upper(), logging.INFO)
        logger.setLevel(log_level)
    
    return logger


# 日志装饰器
def log_function_call(logger: logging.Logger):
    """
    装饰器：记录函数调用
    
    Example:
        >>> @log_function_call(logger)
        >>> def my_function(x, y):
        >>>     return x + y
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.debug(f"调用函数: {func.__name__}")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"函数 {func.__name__} 执行成功")
                return result
            except Exception as e:
                logger.error(f"函数 {func.__name__} 执行失败: {e}", exc_info=True)
                raise
        return wrapper
    return decorator


# 异步日志装饰器
def log_async_function_call(logger: logging.Logger):
    """
    装饰器：记录异步函数调用
    
    Example:
        >>> @log_async_function_call(logger)
        >>> async def my_async_function(x, y):
        >>>     return x + y
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            logger.debug(f"调用异步函数: {func.__name__}")
            try:
                result = await func(*args, **kwargs)
                logger.debug(f"异步函数 {func.__name__} 执行成功")
                return result
            except Exception as e:
                logger.error(f"异步函数 {func.__name__} 执行失败: {e}", exc_info=True)
                raise
        return wrapper
    return decorator


# 日志上下文管理器
class LogContext:
    """
    日志上下文管理器
    
    Example:
        >>> with LogContext(logger, "处理请求"):
        >>>     # 处理逻辑
        >>>     pass
    """
    
    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
    
    def __enter__(self):
        self.logger.info(f"开始: {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.logger.info(f"完成: {self.operation}")
        else:
            self.logger.error(f"失败: {self.operation} - {exc_val}", exc_info=True)
        return False


# 异步日志上下文管理器
class AsyncLogContext:
    """
    异步日志上下文管理器
    
    Example:
        >>> async with AsyncLogContext(logger, "处理请求"):
        >>>     # 异步处理逻辑
        >>>     await some_async_function()
    """
    
    def __init__(self, logger: logging.Logger, operation: str):
        self.logger = logger
        self.operation = operation
    
    async def __aenter__(self):
        self.logger.info(f"开始: {self.operation}")
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.logger.info(f"完成: {self.operation}")
        else:
            self.logger.error(f"失败: {self.operation} - {exc_val}", exc_info=True)
        return False
