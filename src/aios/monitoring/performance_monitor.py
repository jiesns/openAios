"""
性能监控系统

提供系统性能监控、指标收集和分析功能。
"""

import logging
import time
import asyncio
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict, deque
import statistics

logger = logging.getLogger(__name__)


@dataclass
class Metric:
    """性能指标"""
    name: str
    value: float
    timestamp: datetime
    tags: Dict[str, str] = field(default_factory=dict)
    unit: str = ""


@dataclass
class PerformanceStats:
    """性能统计"""
    count: int = 0
    total: float = 0.0
    min: float = float('inf')
    max: float = float('-inf')
    avg: float = 0.0
    p50: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    
    def update(self, value: float):
        """更新统计"""
        self.count += 1
        self.total += value
        self.min = min(self.min, value)
        self.max = max(self.max, value)
        self.avg = self.total / self.count


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(
        self,
        max_history: int = 1000,
        retention_hours: int = 24
    ):
        """
        初始化性能监控器
        
        Args:
            max_history: 最大历史记录数
            retention_hours: 数据保留时间（小时）
        """
        self.max_history = max_history
        self.retention_hours = retention_hours
        
        # 指标存储
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_history))
        self.stats: Dict[str, PerformanceStats] = defaultdict(PerformanceStats)
        
        # 计时器
        self.timers: Dict[str, float] = {}
        
        # 回调
        self.callbacks: List[Callable] = []
        
        # 清理任务
        self._cleanup_task: Optional[asyncio.Task] = None
        self._running = False
    
    def record(
        self,
        name: str,
        value: float,
        tags: Optional[Dict[str, str]] = None,
        unit: str = ""
    ):
        """
        记录指标
        
        Args:
            name: 指标名称
            value: 指标值
            tags: 标签
            unit: 单位
        """
        metric = Metric(
            name=name,
            value=value,
            timestamp=datetime.now(),
            tags=tags or {},
            unit=unit
        )
        
        # 存储指标
        self.metrics[name].append(metric)
        
        # 更新统计
        self.stats[name].update(value)
        
        # 触发回调
        for callback in self.callbacks:
            try:
                callback(metric)
            except Exception as e:
                logger.error(f"回调执行失败: {e}")
    
    def start_timer(self, name: str):
        """
        开始计时
        
        Args:
            name: 计时器名称
        """
        self.timers[name] = time.time()
    
    def stop_timer(self, name: str, tags: Optional[Dict[str, str]] = None):
        """
        停止计时并记录
        
        Args:
            name: 计时器名称
            tags: 标签
        """
        if name not in self.timers:
            logger.warning(f"计时器 {name} 不存在")
            return
        
        elapsed = time.time() - self.timers[name]
        del self.timers[name]
        
        self.record(name, elapsed, tags, "seconds")
    
    def timer(self, name: str, tags: Optional[Dict[str, str]] = None):
        """
        计时器上下文管理器
        
        Args:
            name: 计时器名称
            tags: 标签
        """
        return TimerContext(self, name, tags)
    
    def get_stats(self, name: str) -> Optional[PerformanceStats]:
        """
        获取统计信息
        
        Args:
            name: 指标名称
            
        Returns:
            统计信息
        """
        if name not in self.stats:
            return None
        
        stats = self.stats[name]
        
        # 计算百分位数
        if name in self.metrics and self.metrics[name]:
            values = [m.value for m in self.metrics[name]]
            if values:
                sorted_values = sorted(values)
                stats.p50 = sorted_values[len(sorted_values) // 2]
                stats.p95 = sorted_values[int(len(sorted_values) * 0.95)]
                stats.p99 = sorted_values[int(len(sorted_values) * 0.99)]
        
        return stats
    
    def get_metrics(
        self,
        name: str,
        since: Optional[datetime] = None
    ) -> List[Metric]:
        """
        获取指标历史
        
        Args:
            name: 指标名称
            since: 起始时间
            
        Returns:
            指标列表
        """
        if name not in self.metrics:
            return []
        
        metrics = list(self.metrics[name])
        
        if since:
            metrics = [m for m in metrics if m.timestamp >= since]
        
        return metrics
    
    def get_all_stats(self) -> Dict[str, PerformanceStats]:
        """获取所有统计信息"""
        return {
            name: self.get_stats(name)
            for name in self.stats.keys()
        }
    
    def add_callback(self, callback: Callable):
        """
        添加回调函数
        
        Args:
            callback: 回调函数，接收 Metric 参数
        """
        self.callbacks.append(callback)
    
    def remove_callback(self, callback: Callable):
        """移除回调函数"""
        if callback in self.callbacks:
            self.callbacks.remove(callback)
    
    async def _cleanup_loop(self):
        """清理过期数据"""
        while self._running:
            try:
                cutoff = datetime.now() - timedelta(hours=self.retention_hours)
                
                for name in list(self.metrics.keys()):
                    # 清理过期指标
                    metrics = self.metrics[name]
                    while metrics and metrics[0].timestamp < cutoff:
                        metrics.popleft()
                
                # 每小时清理一次
                await asyncio.sleep(3600)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"清理任务错误: {e}")
    
    async def start(self):
        """启动监控器"""
        if self._running:
            return
        
        self._running = True
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        logger.info("性能监控器已启动")
    
    async def stop(self):
        """停止监控器"""
        if not self._running:
            return
        
        self._running = False
        
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
            self._cleanup_task = None
        
        logger.info("性能监控器已停止")
    
    def reset(self):
        """重置所有数据"""
        self.metrics.clear()
        self.stats.clear()
        self.timers.clear()
        logger.info("性能监控器已重置")


class TimerContext:
    """计时器上下文管理器"""
    
    def __init__(
        self,
        monitor: PerformanceMonitor,
        name: str,
        tags: Optional[Dict[str, str]] = None
    ):
        self.monitor = monitor
        self.name = name
        self.tags = tags
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        self.monitor.record(self.name, elapsed, self.tags, "seconds")
    
    async def __aenter__(self):
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        self.monitor.record(self.name, elapsed, self.tags, "seconds")


# 全局监控器实例
_global_monitor: Optional[PerformanceMonitor] = None


def get_monitor() -> PerformanceMonitor:
    """获取全局监控器实例"""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = PerformanceMonitor()
    return _global_monitor


def record(name: str, value: float, tags: Optional[Dict[str, str]] = None, unit: str = ""):
    """记录指标（使用全局监控器）"""
    get_monitor().record(name, value, tags, unit)


def timer(name: str, tags: Optional[Dict[str, str]] = None):
    """计时器（使用全局监控器）"""
    return get_monitor().timer(name, tags)
