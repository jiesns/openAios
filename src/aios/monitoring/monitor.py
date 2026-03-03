"""
监控管理器

统一管理所有监控功能。
"""

import logging
from typing import Optional

from .metrics import MetricsCollector, get_metrics_collector
from .alerting import AlertManager
from .health import HealthChecker


logger = logging.getLogger(__name__)


class MonitoringManager:
    """
    监控管理器
    
    统一管理指标收集、告警、健康检查等监控功能。
    """
    
    def __init__(
        self,
        enable_metrics: bool = True,
        enable_alerts: bool = True,
        enable_health_check: bool = True
    ):
        """
        初始化监控管理器
        
        Args:
            enable_metrics: 是否启用指标收集
            enable_alerts: 是否启用告警
            enable_health_check: 是否启用健康检查
        """
        self.enable_metrics = enable_metrics
        self.enable_alerts = enable_alerts
        self.enable_health_check = enable_health_check
        
        # 初始化组件
        self.metrics_collector: Optional[MetricsCollector] = None
        self.alert_manager: Optional[AlertManager] = None
        self.health_checker: Optional[HealthChecker] = None
        
        if enable_metrics:
            self.metrics_collector = get_metrics_collector()
            logger.info("指标收集器已启用")
        
        if enable_alerts and enable_metrics:
            self.alert_manager = AlertManager(self.metrics_collector)
            logger.info("告警管理器已启用")
        
        if enable_health_check:
            self.health_checker = HealthChecker()
            logger.info("健康检查器已启用")
        
        logger.info("监控管理器已初始化")
    
    async def start(self) -> None:
        """启动监控"""
        logger.info("正在启动监控...")
        
        if self.alert_manager:
            await self.alert_manager.start()
        
        if self.health_checker:
            await self.health_checker.start()
        
        logger.info("监控已启动")
    
    async def stop(self) -> None:
        """停止监控"""
        logger.info("正在停止监控...")
        
        if self.alert_manager:
            await self.alert_manager.stop()
        
        if self.health_checker:
            await self.health_checker.stop()
        
        logger.info("监控已停止")
    
    def get_metrics_collector(self) -> Optional[MetricsCollector]:
        """获取指标收集器"""
        return self.metrics_collector
    
    def get_alert_manager(self) -> Optional[AlertManager]:
        """获取告警管理器"""
        return self.alert_manager
    
    def get_health_checker(self) -> Optional[HealthChecker]:
        """获取健康检查器"""
        return self.health_checker
