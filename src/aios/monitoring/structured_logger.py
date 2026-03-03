"""
结构化日志系统

提供结构化日志记录、日志聚合和分析功能。
"""

import logging
import json
import sys
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import traceback


class StructuredLogger:
    """结构化日志记录器"""
    
    def __init__(
        self,
        name: str,
        level: int = logging.INFO,
        log_file: Optional[Path] = None,
        json_format: bool = True
    ):
        """
        初始化结构化日志记录器
        
        Args:
            name: 日志记录器名称
            level: 日志级别
            log_file: 日志文件路径
            json_format: 是否使用 JSON 格式
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        self.json_format = json_format
        
        # 清除现有处理器
        self.logger.handlers.clear()
        
        # 添加控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        
        if json_format:
            console_handler.setFormatter(JSONFormatter())
        else:
            console_handler.setFormatter(
                logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                )
            )
        
        self.logger.addHandler(console_handler)
        
        # 添加文件处理器
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(level)
            
            if json_format:
                file_handler.setFormatter(JSONFormatter())
            else:
                file_handler.setFormatter(
                    logging.Formatter(
                        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
                    )
                )
            
            self.logger.addHandler(file_handler)
    
    def _log(
        self,
        level: int,
        message: str,
        **kwargs
    ):
        """
        记录日志
        
        Args:
            level: 日志级别
            message: 日志消息
            **kwargs: 额外的结构化数据
        """
        extra = {'structured_data': kwargs} if kwargs else {}
        self.logger.log(level, message, extra=extra)
    
    def debug(self, message: str, **kwargs):
        """记录 DEBUG 日志"""
        self._log(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """记录 INFO 日志"""
        self._log(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """记录 WARNING 日志"""
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """记录 ERROR 日志"""
        self._log(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """记录 CRITICAL 日志"""
        self._log(logging.CRITICAL, message, **kwargs)
    
    def exception(self, message: str, **kwargs):
        """记录异常日志"""
        kwargs['traceback'] = traceback.format_exc()
        self._log(logging.ERROR, message, **kwargs)


class JSONFormatter(logging.Formatter):
    """JSON 格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        """
        格式化日志记录为 JSON
        
        Args:
            record: 日志记录
            
        Returns:
            JSON 字符串
        """
        log_data = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # 添加结构化数据
        if hasattr(record, 'structured_data'):
            log_data.update(record.structured_data)
        
        # 添加异常信息
        if record.exc_info:
            log_data['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': self.formatException(record.exc_info)
            }
        
        return json.dumps(log_data, ensure_ascii=False)


class LogAggregator:
    """日志聚合器"""
    
    def __init__(self):
        """初始化日志聚合器"""
        self.logs: list = []
        self.max_logs = 10000
    
    def add_log(self, log_data: Dict[str, Any]):
        """
        添加日志
        
        Args:
            log_data: 日志数据
        """
        self.logs.append(log_data)
        
        # 限制日志数量
        if len(self.logs) > self.max_logs:
            self.logs = self.logs[-self.max_logs:]
    
    def get_logs(
        self,
        level: Optional[str] = None,
        since: Optional[datetime] = None,
        limit: int = 100
    ) -> list:
        """
        获取日志
        
        Args:
            level: 日志级别过滤
            since: 时间过滤
            limit: 返回数量限制
            
        Returns:
            日志列表
        """
        logs = self.logs
        
        # 级别过滤
        if level:
            logs = [log for log in logs if log.get('level') == level]
        
        # 时间过滤
        if since:
            logs = [
                log for log in logs
                if datetime.fromisoformat(log.get('timestamp', '')) >= since
            ]
        
        # 限制数量
        return logs[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取日志统计
        
        Returns:
            统计信息
        """
        stats = {
            'total': len(self.logs),
            'by_level': {}
        }
        
        for log in self.logs:
            level = log.get('level', 'UNKNOWN')
            stats['by_level'][level] = stats['by_level'].get(level, 0) + 1
        
        return stats
    
    def clear(self):
        """清空日志"""
        self.logs.clear()


# 全局日志聚合器
_global_aggregator: Optional[LogAggregator] = None


def get_aggregator() -> LogAggregator:
    """获取全局日志聚合器"""
    global _global_aggregator
    if _global_aggregator is None:
        _global_aggregator = LogAggregator()
    return _global_aggregator


def create_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    json_format: bool = True
) -> StructuredLogger:
    """
    创建结构化日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径
        json_format: 是否使用 JSON 格式
        
    Returns:
        结构化日志记录器
    """
    return StructuredLogger(name, level, log_file, json_format)
