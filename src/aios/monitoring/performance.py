"""
AIOS v2 性能监控

提供详细的性能监控和分析功能。
"""

import logging
import time
import asyncio
import functools
import traceback
from typing import Optional, Callable, Any, Dict
from contextlib import contextmanager, asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict

from .metrics import get_metrics_collector


logger = logging.getLogger(__name__)


@dataclass
class PerformanceRecord:
    """性能记录"""
    name: str
    start_time: float
    end_time: Optional[float] = None
    duration: Optional[float] = None
    success: bool = True
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def finish(self, success: bool = True, error: Optional[str] = None):
        """完成记录"""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time
        self.success = success
        self.error = error
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
            "end_time": datetime.fromtimestamp(self.end_time).isoformat() if self.end_time else None,
            "duration": f"{self.duration:.3f}s" if self.duration else None,
            "success": self.success,
            "error": self.error,
            "metadata": self.metadata
        }


class PerformanceMonitor:
    """
    性能监控器
    
    监控和记录系统性能指标。
    """
    
    def __init__(self):
        """初始化性能监控器"""
        self._records: list[PerformanceRecord] = []
        self._active_records: Dict[str, PerformanceRecord] = {}
        self._metrics = get_metrics_collector()
        
        # 统计信息
        self._call_counts: Dict[str, int] = defaultdict(int)
        self._total_durations: Dict[str, float] = defaultdict(float)
        self._error_counts: Dict[str, int] = defaultdict(int)
        
        # 注册指标
        self._register_metrics()
    
    def _register_metrics(self):
        """注册性能指标"""
        from .metrics import MetricType
        
        self._metrics.register_metric(
            "aios_function_calls_total",
            MetricType.COUNTER,
            "Total number of function calls"
        )
        
        self._metrics.register_metric(
            "aios_function_duration_seconds",
            MetricType.HISTOGRAM,
            "Function execution duration in seconds"
        )
        
        self._metrics.register_metric(
            "aios_function_errors_total",
            MetricType.COUNTER,
            "Total number of function errors"
        )
        
        self._metrics.register_metric(
            "aios_active_operations",
            MetricType.GAUGE,
            "Number of active operations"
        )
    
    def start_record(self, name: str, metadata: Optional[Dict[str, Any]] = None) -> PerformanceRecord:
        """
        开始性能记录
        
        Args:
            name: 操作名称
            metadata: 元数据
            
        Returns:
            性能记录
        """
        record = PerformanceRecord(
            name=name,
            start_time=time.time(),
            metadata=metadata or {}
        )
        
        self._active_records[name] = record
        self._call_counts[name] += 1
        
        # 更新指标
        self._metrics.inc_counter("aios_function_calls_total", labels={"function": name})
        self._metrics.set_gauge("aios_active_operations", len(self._active_records))
        
        logger.debug(f"⏱️  开始监控: {name}")
        
        return record
    
    def end_record(
        self,
        name: str,
        success: bool = True,
        error: Optional[str] = None
    ) -> Optional[PerformanceRecord]:
        """
        结束性能记录
        
        Args:
            name: 操作名称
            success: 是否成功
            error: 错误信息
            
        Returns:
            性能记录
        """
        record = self._active_records.pop(name, None)
        
        if record:
            record.finish(success=success, error=error)
            self._records.append(record)
            
            # 更新统计
            self._total_durations[name] += record.duration
            if not success:
                self._error_counts[name] += 1
            
            # 更新指标
            self._metrics.observe_histogram(
                "aios_function_duration_seconds",
                record.duration,
                labels={"function": name}
            )
            
            if not success:
                self._metrics.inc_counter(
                    "aios_function_errors_total",
                    labels={"function": name}
                )
            
            self._metrics.set_gauge("aios_active_operations", len(self._active_records))
            
            # 记录日志
            if success:
                logger.info(
                    f"✅ {name} 完成 | 耗时: {record.duration:.3f}s | "
                    f"元数据: {record.metadata}"
                )
            else:
                logger.error(
                    f"❌ {name} 失败 | 耗时: {record.duration:.3f}s | "
                    f"错误: {error} | 元数据: {record.metadata}"
                )
            
            # 限制记录数量
            if len(self._records) > 1000:
                self._records.pop(0)
            
            return record
        
        return None
    
    @contextmanager
    def monitor(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        """
        性能监控上下文管理器（同步）
        
        Args:
            name: 操作名称
            metadata: 元数据
            
        Example:
            with monitor.monitor("my_operation"):
                # 执行操作
                pass
        """
        record = self.start_record(name, metadata)
        
        try:
            yield record
            self.end_record(name, success=True)
        except Exception as e:
            self.end_record(name, success=False, error=str(e))
            raise
    
    @asynccontextmanager
    async def monitor_async(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        """
        性能监控上下文管理器（异步）
        
        Args:
            name: 操作名称
            metadata: 元数据
            
        Example:
            async with monitor.monitor_async("my_async_operation"):
                # 执行异步操作
                await some_async_function()
        """
        record = self.start_record(name, metadata)
        
        try:
            yield record
            self.end_record(name, success=True)
        except Exception as e:
            self.end_record(name, success=False, error=str(e))
            raise
    
    def get_statistics(self, name: Optional[str] = None) -> Dict[str, Any]:
        """
        获取统计信息
        
        Args:
            name: 操作名称（可选，不指定则返回所有）
            
        Returns:
            统计信息
        """
        if name:
            call_count = self._call_counts.get(name, 0)
            total_duration = self._total_durations.get(name, 0.0)
            error_count = self._error_counts.get(name, 0)
            
            return {
                "name": name,
                "call_count": call_count,
                "total_duration": f"{total_duration:.3f}s",
                "avg_duration": f"{total_duration / call_count:.3f}s" if call_count > 0 else "0.000s",
                "error_count": error_count,
                "error_rate": f"{error_count / call_count * 100:.2f}%" if call_count > 0 else "0.00%"
            }
        
        # 返回所有统计
        stats = {}
        for op_name in self._call_counts.keys():
            stats[op_name] = self.get_statistics(op_name)
        
        return stats
    
    def get_recent_records(self, limit: int = 10) -> list[Dict[str, Any]]:
        """
        获取最近的记录
        
        Args:
            limit: 记录数量
            
        Returns:
            记录列表
        """
        return [record.to_dict() for record in self._records[-limit:]]
    
    def get_active_operations(self) -> list[str]:
        """
        获取活跃的操作
        
        Returns:
            操作名称列表
        """
        return list(self._active_records.keys())
    
    def print_summary(self):
        """打印性能摘要"""
        logger.info("=" * 80)
        logger.info("性能监控摘要")
        logger.info("=" * 80)
        
        stats = self.get_statistics()
        
        if not stats:
            logger.info("暂无性能数据")
            return
        
        # 按调用次数排序
        sorted_stats = sorted(
            stats.items(),
            key=lambda x: x[1]["call_count"],
            reverse=True
        )
        
        logger.info(f"{'操作名称':<40} {'调用次数':<10} {'平均耗时':<12} {'错误率':<10}")
        logger.info("-" * 80)
        
        for name, stat in sorted_stats:
            logger.info(
                f"{name:<40} {stat['call_count']:<10} "
                f"{stat['avg_duration']:<12} {stat['error_rate']:<10}"
            )
        
        logger.info("=" * 80)
    
    def reset(self):
        """重置监控数据"""
        self._records.clear()
        self._active_records.clear()
        self._call_counts.clear()
        self._total_durations.clear()
        self._error_counts.clear()
        
        logger.info("性能监控数据已重置")


# 全局性能监控器
_performance_monitor: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """
    获取全局性能监控器
    
    Returns:
        性能监控器实例
    """
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor


# 装饰器
def monitor_performance(name: Optional[str] = None, log_args: bool = False):
    """
    性能监控装饰器（同步函数）
    
    Args:
        name: 操作名称（默认使用函数名）
        log_args: 是否记录参数
        
    Example:
        @monitor_performance()
        def my_function(x, y):
            return x + y
    """
    def decorator(func: Callable) -> Callable:
        op_name = name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            
            metadata = {}
            if log_args:
                metadata["args"] = str(args)
                metadata["kwargs"] = str(kwargs)
            
            with monitor.monitor(op_name, metadata):
                return func(*args, **kwargs)
        
        return wrapper
    return decorator


def monitor_performance_async(name: Optional[str] = None, log_args: bool = False):
    """
    性能监控装饰器（异步函数）
    
    Args:
        name: 操作名称（默认使用函数名）
        log_args: 是否记录参数
        
    Example:
        @monitor_performance_async()
        async def my_async_function(x, y):
            return x + y
    """
    def decorator(func: Callable) -> Callable:
        op_name = name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            
            metadata = {}
            if log_args:
                metadata["args"] = str(args)
                metadata["kwargs"] = str(kwargs)
            
            async with monitor.monitor_async(op_name, metadata):
                return await func(*args, **kwargs)
        
        return wrapper
    return decorator
