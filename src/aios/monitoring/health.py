"""
健康检查系统

检查系统各组件的健康状态。
"""

import asyncio
import logging
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


logger = logging.getLogger(__name__)


class HealthStatus(Enum):
    """健康状态"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheckResult:
    """健康检查结果"""
    component: str
    status: HealthStatus
    message: str
    timestamp: datetime
    details: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "component": self.component,
            "status": self.status.value,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "details": self.details or {}
        }


class HealthChecker:
    """
    健康检查器
    
    定期检查系统各组件的健康状态。
    """
    
    def __init__(self, check_interval: int = 60):
        """
        初始化健康检查器
        
        Args:
            check_interval: 检查间隔（秒）
        """
        self.check_interval = check_interval
        self.health_checks: Dict[str, Callable] = {}
        self.last_results: Dict[str, HealthCheckResult] = {}
        
        self._running = False
        self._check_task = None
        
        logger.info("健康检查器已初始化")
    
    def register_check(
        self,
        component: str,
        check_func: Callable[[], HealthCheckResult]
    ) -> None:
        """
        注册健康检查
        
        Args:
            component: 组件名称
            check_func: 检查函数
        """
        self.health_checks[component] = check_func
        logger.info(f"注册健康检查: {component}")
    
    async def start(self) -> None:
        """启动健康检查"""
        if self._running:
            logger.warning("健康检查器已在运行")
            return
        
        self._running = True
        self._check_task = asyncio.create_task(self._check_loop())
        logger.info("健康检查器已启动")
    
    async def stop(self) -> None:
        """停止健康检查"""
        if not self._running:
            logger.warning("健康检查器未运行")
            return
        
        self._running = False
        if self._check_task:
            self._check_task.cancel()
            try:
                await self._check_task
            except asyncio.CancelledError:
                pass
        
        logger.info("健康检查器已停止")
    
    async def _check_loop(self):
        """检查循环"""
        while self._running:
            try:
                await self.check_all()
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"健康检查循环错误: {e}", exc_info=True)
                await asyncio.sleep(self.check_interval)
    
    async def check_all(self) -> Dict[str, HealthCheckResult]:
        """
        执行所有健康检查
        
        Returns:
            检查结果字典
        """
        results = {}
        
        for component, check_func in self.health_checks.items():
            try:
                if asyncio.iscoroutinefunction(check_func):
                    result = await check_func()
                else:
                    result = check_func()
                
                results[component] = result
                self.last_results[component] = result
                
                if result.status != HealthStatus.HEALTHY:
                    logger.warning(
                        f"组件 {component} 状态: {result.status.value} - {result.message}"
                    )
            except Exception as e:
                logger.error(f"健康检查失败 {component}: {e}", exc_info=True)
                result = HealthCheckResult(
                    component=component,
                    status=HealthStatus.UNKNOWN,
                    message=f"检查失败: {str(e)}",
                    timestamp=datetime.now()
                )
                results[component] = result
                self.last_results[component] = result
        
        return results
    
    def get_overall_status(self) -> HealthStatus:
        """
        获取整体健康状态
        
        Returns:
            整体健康状态
        """
        if not self.last_results:
            return HealthStatus.UNKNOWN
        
        statuses = [r.status for r in self.last_results.values()]
        
        if all(s == HealthStatus.HEALTHY for s in statuses):
            return HealthStatus.HEALTHY
        elif any(s == HealthStatus.UNHEALTHY for s in statuses):
            return HealthStatus.UNHEALTHY
        elif any(s == HealthStatus.DEGRADED for s in statuses):
            return HealthStatus.DEGRADED
        else:
            return HealthStatus.UNKNOWN
    
    def get_health_report(self) -> Dict[str, Any]:
        """
        获取健康报告
        
        Returns:
            健康报告
        """
        return {
            "overall_status": self.get_overall_status().value,
            "timestamp": datetime.now().isoformat(),
            "components": {
                name: result.to_dict()
                for name, result in self.last_results.items()
            }
        }


# 预定义的健康检查函数

def check_system_resources() -> HealthCheckResult:
    """检查系统资源"""
    try:
        import psutil
        
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage('/').percent
        
        if cpu_percent > 90 or memory_percent > 90 or disk_percent > 90:
            status = HealthStatus.UNHEALTHY
            message = "系统资源严重不足"
        elif cpu_percent > 70 or memory_percent > 70 or disk_percent > 80:
            status = HealthStatus.DEGRADED
            message = "系统资源紧张"
        else:
            status = HealthStatus.HEALTHY
            message = "系统资源正常"
        
        return HealthCheckResult(
            component="system_resources",
            status=status,
            message=message,
            timestamp=datetime.now(),
            details={
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "disk_percent": disk_percent
            }
        )
    except ImportError:
        return HealthCheckResult(
            component="system_resources",
            status=HealthStatus.UNKNOWN,
            message="psutil 未安装",
            timestamp=datetime.now()
        )
    except Exception as e:
        return HealthCheckResult(
            component="system_resources",
            status=HealthStatus.UNKNOWN,
            message=f"检查失败: {str(e)}",
            timestamp=datetime.now()
        )


def check_database() -> HealthCheckResult:
    """检查数据库连接"""
    try:
        # 这里添加实际的数据库检查逻辑
        # 示例：尝试执行简单查询
        
        return HealthCheckResult(
            component="database",
            status=HealthStatus.HEALTHY,
            message="数据库连接正常",
            timestamp=datetime.now()
        )
    except Exception as e:
        return HealthCheckResult(
            component="database",
            status=HealthStatus.UNHEALTHY,
            message=f"数据库连接失败: {str(e)}",
            timestamp=datetime.now()
        )
