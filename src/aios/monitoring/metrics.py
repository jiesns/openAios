"""
指标收集系统

收集和管理系统运行指标。
"""

import time
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict, deque
import threading


logger = logging.getLogger(__name__)


class MetricType(Enum):
    """指标类型"""
    COUNTER = "counter"      # 计数器（只增不减）
    GAUGE = "gauge"          # 仪表（可增可减）
    HISTOGRAM = "histogram"  # 直方图（分布统计）
    SUMMARY = "summary"      # 摘要（百分位数）


@dataclass
class Metric:
    """指标数据"""
    name: str
    type: MetricType
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    help_text: str = ""


@dataclass
class HistogramBucket:
    """直方图桶"""
    le: float  # 上限
    count: int = 0


class MetricsCollector:
    """
    指标收集器
    
    收集和管理各类系统指标，支持 Prometheus 格式导出。
    """
    
    def __init__(self):
        """初始化指标收集器"""
        self._metrics: Dict[str, Metric] = {}
        self._histograms: Dict[str, List[HistogramBucket]] = {}
        self._summaries: Dict[str, deque] = {}
        self._lock = threading.Lock()
        
        # 默认直方图桶
        self.default_buckets = [0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 
                               0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0, float('inf')]
        
        # 摘要窗口大小
        self.summary_window_size = 1000
        
        logger.info("指标收集器已初始化")
    
    def counter(
        self,
        name: str,
        value: float = 1.0,
        labels: Optional[Dict[str, str]] = None,
        help_text: str = ""
    ) -> None:
        """
        增加计数器
        
        Args:
            name: 指标名称
            value: 增加值
            labels: 标签
            help_text: 帮助文本
        """
        with self._lock:
            key = self._make_key(name, labels)
            
            if key in self._metrics:
                self._metrics[key].value += value
                self._metrics[key].timestamp = time.time()
            else:
                self._metrics[key] = Metric(
                    name=name,
                    type=MetricType.COUNTER,
                    value=value,
                    labels=labels or {},
                    help_text=help_text
                )
    
    def gauge(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
        help_text: str = ""
    ) -> None:
        """
        设置仪表值
        
        Args:
            name: 指标名称
            value: 值
            labels: 标签
            help_text: 帮助文本
        """
        with self._lock:
            key = self._make_key(name, labels)
            
            self._metrics[key] = Metric(
                name=name,
                type=MetricType.GAUGE,
                value=value,
                labels=labels or {},
                help_text=help_text
            )
    
    def histogram(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
        buckets: Optional[List[float]] = None,
        help_text: str = ""
    ) -> None:
        """
        记录直方图值
        
        Args:
            name: 指标名称
            value: 值
            labels: 标签
            buckets: 桶边界
            help_text: 帮助文本
        """
        with self._lock:
            key = self._make_key(name, labels)
            
            # 初始化桶
            if key not in self._histograms:
                bucket_list = buckets or self.default_buckets
                self._histograms[key] = [
                    HistogramBucket(le=le) for le in bucket_list
                ]
            
            # 更新桶计数
            for bucket in self._histograms[key]:
                if value <= bucket.le:
                    bucket.count += 1
            
            # 更新总和和计数
            sum_key = f"{key}_sum"
            count_key = f"{key}_count"
            
            if sum_key in self._metrics:
                self._metrics[sum_key].value += value
            else:
                self._metrics[sum_key] = Metric(
                    name=f"{name}_sum",
                    type=MetricType.COUNTER,
                    value=value,
                    labels=labels or {},
                    help_text=help_text
                )
            
            if count_key in self._metrics:
                self._metrics[count_key].value += 1
            else:
                self._metrics[count_key] = Metric(
                    name=f"{name}_count",
                    type=MetricType.COUNTER,
                    value=1,
                    labels=labels or {},
                    help_text=help_text
                )
    
    def summary(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
        help_text: str = ""
    ) -> None:
        """
        记录摘要值
        
        Args:
            name: 指标名称
            value: 值
            labels: 标签
            help_text: 帮助文本
        """
        with self._lock:
            key = self._make_key(name, labels)
            
            # 初始化窗口
            if key not in self._summaries:
                self._summaries[key] = deque(maxlen=self.summary_window_size)
            
            # 添加值
            self._summaries[key].append(value)
            
            # 更新总和和计数
            sum_key = f"{key}_sum"
            count_key = f"{key}_count"
            
            if sum_key in self._metrics:
                self._metrics[sum_key].value += value
            else:
                self._metrics[sum_key] = Metric(
                    name=f"{name}_sum",
                    type=MetricType.COUNTER,
                    value=value,
                    labels=labels or {},
                    help_text=help_text
                )
            
            if count_key in self._metrics:
                self._metrics[count_key].value += 1
            else:
                self._metrics[count_key] = Metric(
                    name=f"{name}_count",
                    type=MetricType.COUNTER,
                    value=1,
                    labels=labels or {},
                    help_text=help_text
                )
    
    def get_metric(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None
    ) -> Optional[Metric]:
        """获取指标"""
        key = self._make_key(name, labels)
        return self._metrics.get(key)
    
    def get_all_metrics(self) -> List[Metric]:
        """获取所有指标"""
        with self._lock:
            return list(self._metrics.values())
    
    def get_histogram_quantiles(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None,
        quantiles: Optional[List[float]] = None
    ) -> Dict[float, float]:
        """
        获取直方图分位数
        
        Args:
            name: 指标名称
            labels: 标签
            quantiles: 分位数列表（如 [0.5, 0.9, 0.99]）
            
        Returns:
            分位数值字典
        """
        key = self._make_key(name, labels)
        
        if key not in self._histograms:
            return {}
        
        quantiles = quantiles or [0.5, 0.9, 0.95, 0.99]
        buckets = self._histograms[key]
        
        # 计算总数
        total = buckets[-1].count if buckets else 0
        if total == 0:
            return {q: 0.0 for q in quantiles}
        
        # 计算分位数
        result = {}
        for q in quantiles:
            target = total * q
            for i, bucket in enumerate(buckets):
                if bucket.count >= target:
                    result[q] = bucket.le
                    break
        
        return result
    
    def get_summary_quantiles(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None,
        quantiles: Optional[List[float]] = None
    ) -> Dict[float, float]:
        """
        获取摘要分位数
        
        Args:
            name: 指标名称
            labels: 标签
            quantiles: 分位数列表
            
        Returns:
            分位数值字典
        """
        key = self._make_key(name, labels)
        
        if key not in self._summaries or not self._summaries[key]:
            return {}
        
        quantiles = quantiles or [0.5, 0.9, 0.95, 0.99]
        values = sorted(self._summaries[key])
        
        result = {}
        for q in quantiles:
            index = int(len(values) * q)
            if index >= len(values):
                index = len(values) - 1
            result[q] = values[index]
        
        return result
    
    def export_prometheus(self) -> str:
        """
        导出 Prometheus 格式指标
        
        Returns:
            Prometheus 格式文本
        """
        lines = []
        
        with self._lock:
            # 按名称分组
            metrics_by_name = defaultdict(list)
            for metric in self._metrics.values():
                metrics_by_name[metric.name].append(metric)
            
            # 导出每个指标
            for name, metrics in sorted(metrics_by_name.items()):
                # 帮助文本
                if metrics[0].help_text:
                    lines.append(f"# HELP {name} {metrics[0].help_text}")
                
                # 类型
                lines.append(f"# TYPE {name} {metrics[0].type.value}")
                
                # 值
                for metric in metrics:
                    labels_str = self._format_labels(metric.labels)
                    lines.append(f"{name}{labels_str} {metric.value}")
            
            # 导出直方图
            for key, buckets in self._histograms.items():
                name = key.split('|')[0]
                labels = self._parse_key(key)[1]
                
                for bucket in buckets:
                    bucket_labels = {**labels, 'le': str(bucket.le)}
                    labels_str = self._format_labels(bucket_labels)
                    lines.append(f"{name}_bucket{labels_str} {bucket.count}")
        
        return '\n'.join(lines) + '\n'
    
    def reset(self) -> None:
        """重置所有指标"""
        with self._lock:
            self._metrics.clear()
            self._histograms.clear()
            self._summaries.clear()
        logger.info("指标已重置")
    
    def _make_key(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None
    ) -> str:
        """生成指标键"""
        if not labels:
            return name
        
        label_str = ','.join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}|{label_str}"
    
    def _parse_key(self, key: str) -> tuple:
        """解析指标键"""
        if '|' not in key:
            return key, {}
        
        name, label_str = key.split('|', 1)
        labels = {}
        for pair in label_str.split(','):
            k, v = pair.split('=', 1)
            labels[k] = v
        
        return name, labels
    
    def _format_labels(self, labels: Dict[str, str]) -> str:
        """格式化标签"""
        if not labels:
            return ""
        
        label_pairs = [f'{k}="{v}"' for k, v in sorted(labels.items())]
        return '{' + ','.join(label_pairs) + '}'


# 全局指标收集器实例
_global_collector = None


def get_metrics_collector() -> MetricsCollector:
    """获取全局指标收集器"""
    global _global_collector
    if _global_collector is None:
        _global_collector = MetricsCollector()
    return _global_collector
