"""
工具模块

提供通用的工具函数和日志配置。
"""

from .logging_config import (
    setup_logging,
    get_logger,
    log_function_call,
    log_async_function_call,
    LogContext,
    AsyncLogContext,
)

from .common import (
    safe_async_call,
    safe_call,
    validate_config,
    retry_on_exception,
    async_retry_on_exception,
    ensure_dir,
    read_file_safe,
    write_file_safe,
    parse_bool,
    truncate_string,
)

__all__ = [
    # 日志配置
    'setup_logging',
    'get_logger',
    'log_function_call',
    'log_async_function_call',
    'LogContext',
    'AsyncLogContext',
    # 通用工具
    'safe_async_call',
    'safe_call',
    'validate_config',
    'retry_on_exception',
    'async_retry_on_exception',
    'ensure_dir',
    'read_file_safe',
    'write_file_safe',
    'parse_bool',
    'truncate_string',
]
