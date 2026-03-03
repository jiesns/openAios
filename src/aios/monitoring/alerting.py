"""
告警系统

监控指标并触发告警。
"""

import asyncio
import logging
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum


logger = logging.getLogger(__name__)


class AlertLevel(Enum):
    """告警级别"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertCondition(Enum):
    """告警条件"""
    GREATER_THAN = "gt"
    LESS_THAN = "lt"
    EQUAL = "eq"
    NOT_EQUAL = "ne"
    GREATER_EQUAL = "ge"
    LESS_EQUAL = "le"


@dataclass
class AlertRule:
    """告警规则"""
    name: str
    metric_name: str
    condition: AlertCondition
    threshold: float
    level: AlertLevel
    duration: int = 60  # 持续时间（秒）
    labels: Dict[str, str] = field(default_factory=dict)
    message: str = ""
    enabled: bool = True
    
    # 内部状态
    _triggered_at: Optional[datetime] = None
    _last_check: Optional[datetime] = None
    _alert_sent: bool = False


@dataclass
class Alert:
    """告警"""
    rule_name: str
    level: AlertLevel
    message: str
    metric_name: str
    metric_value: float
    threshold: float
    triggered_at: datetime
    labels: Dict[str, str] = field(default_factory=dict)
    resolved: bool = False
    resolved_at: Optional[datetime] = None


class AlertManager:
    """
    告警管理器
    
    管理告警规则，监控指标，触发告警。
    """
    
    def __init__(self, metrics_collector):
        """
        初始化告警管理器
        
        Args:
            metrics_collector: 指标收集器实例
        """
        self.metrics_collector = metrics_collector
        self.rules: Dict[str, AlertRule] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.max_history = 1000
        
        # 告警回调
        self.alert_callbacks: List[Callable[[Alert], Any]] = []
        
        # 监控任务
        self._monitor_task = None
        self._running = False
        
        logger.info("告警管理器已初始化")
    
    def add_rule(self, rule: AlertRule) -> None:
        """
        添加告警规则
        
        Args:
            rule: 告警规则
        """
        self.rules[rule.name] = rule
        logger.info(f"添加告警规则: {rule.name}")
    
    def remove_rule(self, rule_name: str) -> bool:
        """
        删除告警规则
        
        Args:
            rule_name: 规则名称
            
        Returns:
            是否成功删除
        """
        if rule_name in self.rules:
            del self.rules[rule_name]
            logger.info(f"删除告警规则: {rule_name}")
            return True
        return False
    
    def enable_rule(self, rule_name: str) -> bool:
        """启用规则"""
        if rule_name in self.rules:
            self.rules[rule_name].enabled = True
            logger.info(f"启用告警规则: {rule_name}")
            return True
        return False
    
    def disable_rule(self, rule_name: str) -> bool:
        """禁用规则"""
        if rule_name in self.rules:
            self.rules[rule_name].enabled = False
            logger.info(f"禁用告警规则: {rule_name}")
            return True
        return False
    
    def add_alert_callback(self, callback: Callable[[Alert], Any]) -> None:
        """
        添加告警回调
        
        Args:
            callback: 回调函数
        """
        self.alert_callbacks.append(callback)
    
    async def start(self) -> None:
        """启动告警监控"""
        if self._running:
            logger.warning("告警管理器已在运行")
            return
        
        self._running = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())
        logger.info("告警管理器已启动")
    
    async def stop(self) -> None:
        """停止告警监控"""
        if not self._running:
            logger.warning("告警管理器未运行")
            return
        
        self._running = False
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
        
        logger.info("告警管理器已停止")
    
    async def _monitor_loop(self):
        """监控循环"""
        while self._running:
            try:
                await self._check_rules()
                await asyncio.sleep(10)  # 每 10 秒检查一次
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"监控循环错误: {e}", exc_info=True)
                await asyncio.sleep(10)
    
    async def _check_rules(self):
        """检查所有规则"""
        now = datetime.now()
        
        for rule in self.rules.values():
            if not rule.enabled:
                continue
            
            try:
                await self._check_rule(rule, now)
            except Exception as e:
                logger.error(f"检查规则失败 {rule.name}: {e}", exc_info=True)
    
    async def _check_rule(self, rule: AlertRule, now: datetime):
        """检查单个规则"""
        # 获取指标值
        metric = self.metrics_collector.get_metric(
            rule.metric_name,
            rule.labels
        )
        
        if metric is None:
            return
        
        # 检查条件
        triggered = self._evaluate_condition(
            metric.value,
            rule.condition,
            rule.threshold
        )
        
        if triggered:
            # 记录触发时间
            if rule._triggered_at is None:
                rule._triggered_at = now
            
            # 检查持续时间
            duration = (now - rule._triggered_at).total_seconds()
            
            if duration >= rule.duration and not rule._alert_sent:
                # 触发告警
                await self._trigger_alert(rule, metric.value, now)
                rule._alert_sent = True
        else:
            # 重置状态
            if rule._triggered_at is not None:
                # 如果之前有告警，标记为已解决
                if rule._alert_sent:
                    await self._resolve_alert(rule.name, now)
                
                rule._triggered_at = None
                rule._alert_sent = False
        
        rule._last_check = now
    
    def _evaluate_condition(
        self,
        value: float,
        condition: AlertCondition,
        threshold: float
    ) -> bool:
        """评估条件"""
        if condition == AlertCondition.GREATER_THAN:
            return value > threshold
        elif condition == AlertCondition.LESS_THAN:
            return value < threshold
        elif condition == AlertCondition.EQUAL:
            return value == threshold
        elif condition == AlertCondition.NOT_EQUAL:
            return value != threshold
        elif condition == AlertCondition.GREATER_EQUAL:
            return value >= threshold
        elif condition == AlertCondition.LESS_EQUAL:
            return value <= threshold
        return False
    
    async def _trigger_alert(
        self,
        rule: AlertRule,
        metric_value: float,
        now: datetime
    ):
        """触发告警"""
        # 创建告警
        alert = Alert(
            rule_name=rule.name,
            level=rule.level,
            message=rule.message or f"{rule.metric_name} {rule.condition.value} {rule.threshold}",
            metric_name=rule.metric_name,
            metric_value=metric_value,
            threshold=rule.threshold,
            triggered_at=now,
            labels=rule.labels
        )
        
        # 保存告警
        self.active_alerts[rule.name] = alert
        self.alert_history.append(alert)
        
        # 限制历史记录数量
        if len(self.alert_history) > self.max_history:
            self.alert_history = self.alert_history[-self.max_history:]
        
        logger.warning(
            f"告警触发: [{alert.level.value.upper()}] {alert.rule_name} - {alert.message}"
        )
        
        # 调用回调
        for callback in self.alert_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(alert)
                else:
                    callback(alert)
            except Exception as e:
                logger.error(f"告警回调失败: {e}", exc_info=True)
    
    async def _resolve_alert(self, rule_name: str, now: datetime):
        """解决告警"""
        if rule_name in self.active_alerts:
            alert = self.active_alerts[rule_name]
            alert.resolved = True
            alert.resolved_at = now
            
            del self.active_alerts[rule_name]
            
            logger.info(f"告警已解决: {rule_name}")
    
    def get_active_alerts(self) -> List[Alert]:
        """获取活跃告警"""
        return list(self.active_alerts.values())
    
    def get_alert_history(
        self,
        level: Optional[AlertLevel] = None,
        limit: int = 100
    ) -> List[Alert]:
        """
        获取告警历史
        
        Args:
            level: 告警级别过滤
            limit: 返回数量限制
            
        Returns:
            告警列表
        """
        history = self.alert_history
        
        if level:
            history = [a for a in history if a.level == level]
        
        return history[-limit:]
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """
        获取告警统计
        
        Returns:
            统计信息
        """
        # 按级别统计
        level_stats = {}
        for level in AlertLevel:
            level_stats[level.value] = len([
                a for a in self.alert_history
                if a.level == level
            ])
        
        # 按规则统计
        rule_stats = {}
        for alert in self.alert_history:
            if alert.rule_name not in rule_stats:
                rule_stats[alert.rule_name] = 0
            rule_stats[alert.rule_name] += 1
        
        return {
            "active_alerts": len(self.active_alerts),
            "total_alerts": len(self.alert_history),
            "level_stats": level_stats,
            "rule_stats": rule_stats,
            "enabled_rules": len([r for r in self.rules.values() if r.enabled]),
            "total_rules": len(self.rules)
        }


# 便捷函数

def create_cpu_alert_rule(threshold: float = 80.0) -> AlertRule:
    """创建 CPU 使用率告警规则"""
    return AlertRule(
        name="high_cpu_usage",
        metric_name="system_cpu_percent",
        condition=AlertCondition.GREATER_THAN,
        threshold=threshold,
        level=AlertLevel.WARNING,
        duration=60,
        message=f"CPU 使用率超过 {threshold}%"
    )


def create_memory_alert_rule(threshold: float = 80.0) -> AlertRule:
    """创建内存使用率告警规则"""
    return AlertRule(
        name="high_memory_usage",
        metric_name="system_memory_percent",
        condition=AlertCondition.GREATER_THAN,
        threshold=threshold,
        level=AlertLevel.WARNING,
        duration=60,
        message=f"内存使用率超过 {threshold}%"
    )


def create_error_rate_alert_rule(threshold: float = 0.05) -> AlertRule:
    """创建错误率告警规则"""
    return AlertRule(
        name="high_error_rate",
        metric_name="error_rate",
        condition=AlertCondition.GREATER_THAN,
        threshold=threshold,
        level=AlertLevel.ERROR,
        duration=300,
        message=f"错误率超过 {threshold*100}%"
    )


def create_response_time_alert_rule(threshold: float = 1.0) -> AlertRule:
    """创建响应时间告警规则"""
    return AlertRule(
        name="slow_response_time",
        metric_name="response_time_seconds",
        condition=AlertCondition.GREATER_THAN,
        threshold=threshold,
        level=AlertLevel.WARNING,
        duration=180,
        message=f"响应时间超过 {threshold} 秒"
    )
