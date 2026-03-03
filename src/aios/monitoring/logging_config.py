"""
AIOS v2 日志配置

提供统一的日志配置和管理，支持详细日志输出。
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
import sys


# 详细的日志格式
DETAILED_FORMAT = (
    "%(asctime)s.%(msecs)03d [%(levelname)-8s] "
    "[%(name)s:%(funcName)s:%(lineno)d] "
    "%(message)s"
)

# 简单的日志格式
SIMPLE_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

# 控制台彩色日志格式
COLORED_FORMAT = (
    "\033[90m%(asctime)s\033[0m "
    "[\033[%(levelcolor)s%(levelname)-8s\033[0m] "
    "\033[36m%(name)s\033[0m: "
    "%(message)s"
)


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器"""
    
    COLORS = {
        'DEBUG': '34',    # 蓝色
        'INFO': '32',     # 绿色
        'WARNING': '33',  # 黄色
        'ERROR': '31',    # 红色
        'CRITICAL': '35', # 紫色
    }
    
    def format(self, record):
        # 添加颜色代码
        record.levelcolor = self.COLORS.get(record.levelname, '37')
        return super().format(record)


def setup_logging(
    log_file: Optional[str] = None,
    log_level: str = "INFO",
    log_rotation: str = "daily",
    log_retention: int = 7,
    console_output: bool = True,
    detailed: bool = False,
    colored: bool = True
) -> None:
    """
    配置日志系统
    
    Args:
        log_file: 日志文件路径
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_rotation: 日志轮转策略 (daily, weekly, size)
        log_retention: 日志保留天数
        console_output: 是否输出到控制台
        detailed: 是否使用详细格式
        colored: 是否使用彩色输出（仅控制台）
    """
    # 创建根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 选择日志格式
    if detailed:
        log_format = DETAILED_FORMAT
        date_format = "%Y-%m-%d %H:%M:%S"
    else:
        log_format = SIMPLE_FORMAT
        date_format = "%Y-%m-%d %H:%M:%S"
    
    # 控制台处理器
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        
        if colored and sys.stdout.isatty():
            # 使用彩色格式
            console_formatter = ColoredFormatter(
                fmt=COLORED_FORMAT,
                datefmt=date_format
            )
        else:
            console_formatter = logging.Formatter(
                fmt=log_format,
                datefmt=date_format
            )
        
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 文件始终使用详细格式
        file_formatter = logging.Formatter(
            fmt=DETAILED_FORMAT,
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        if log_rotation == "daily":
            file_handler = logging.handlers.TimedRotatingFileHandler(
                filename=log_file,
                when="midnight",
                interval=1,
                backupCount=log_retention,
                encoding="utf-8"
            )
        elif log_rotation == "weekly":
            file_handler = logging.handlers.TimedRotatingFileHandler(
                filename=log_file,
                when="W0",  # 每周一
                interval=1,
                backupCount=log_retention,
                encoding="utf-8"
            )
        elif log_rotation == "size":
            file_handler = logging.handlers.RotatingFileHandler(
                filename=log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=log_retention,
                encoding="utf-8"
            )
        else:
            file_handler = logging.FileHandler(
                filename=log_file,
                encoding="utf-8"
            )
        
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    # 记录配置信息
    logging.info("=" * 80)
    logging.info("AIOS v2 日志系统已配置")
    logging.info(f"日志级别: {log_level}")
    logging.info(f"日志文件: {log_file or '未配置'}")
    logging.info(f"详细模式: {'是' if detailed else '否'}")
    logging.info(f"彩色输出: {'是' if (colored and console_output) else '否'}")
    logging.info("=" * 80)


def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别（可选）
        
    Returns:
        日志记录器
    """
    logger = logging.getLogger(name)
    
    if level:
        logger.setLevel(getattr(logging, level.upper()))
    
    return logger


def set_module_log_level(module_name: str, level: str) -> None:
    """
    设置特定模块的日志级别
    
    Args:
        module_name: 模块名称
        level: 日志级别
    """
    logger = logging.getLogger(module_name)
    logger.setLevel(getattr(logging, level.upper()))
    logging.info(f"设置模块 {module_name} 日志级别为 {level}")


def enable_debug_logging() -> None:
    """启用调试日志"""
    logging.getLogger().setLevel(logging.DEBUG)
    logging.info("已启用调试日志")


def disable_debug_logging() -> None:
    """禁用调试日志"""
    logging.getLogger().setLevel(logging.INFO)
    logging.info("已禁用调试日志")

