"""
AIOS v2 心跳系统

定期检查代理状态和系统健康。
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, time
from pathlib import Path


logger = logging.getLogger(__name__)


@dataclass
class HeartbeatReport:
    """心跳报告"""
    agent_id: str
    timestamp: datetime
    status: str  # healthy, warning, error
    metrics: Dict[str, Any] = field(default_factory=dict)
    checklist: Dict[str, bool] = field(default_factory=dict)
    message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "agent_id": self.agent_id,
            "timestamp": self.timestamp.isoformat(),
            "status": self.status,
            "metrics": self.metrics,
            "checklist": self.checklist,
            "message": self.message
        }


class HeartbeatSystem:
    """
    心跳系统
    
    定期检查代理状态，生成健康报告。
    """
    
    def __init__(
        self,
        agent_id: str,
        interval: int = 1800,  # 秒
        active_hours: Optional[Dict[str, str]] = None,
        checklist_file: Optional[str] = None
    ):
        """
        初始化心跳系统
        
        Args:
            agent_id: 代理 ID
            interval: 心跳间隔（秒）
            active_hours: 活动时间段 {"start": "08:00", "end": "22:00"}
            checklist_file: 检查清单文件路径
        """
        self.agent_id = agent_id
        self.interval = interval
        self.active_hours = active_hours or {"start": "08:00", "end": "22:00"}
        self.checklist_file = Path(checklist_file) if checklist_file else None
        
        # 检查清单
        self._checklist: Dict[str, str] = {}
        
        # 心跳历史
        self._reports: List[HeartbeatReport] = []
        self._max_reports = 100
        
        # 运行状态
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        # 指标收集器
        self._metric_collectors: Dict[str, Any] = {}
    
    async def start(self) -> None:
        """启动心跳系统"""
        if self._running:
            logger.warning(f"心跳系统已在运行: {self.agent_id}")
            return
        
        # 加载检查清单
        if self.checklist_file and self.checklist_file.exists():
            await self._load_checklist()
        
        self._running = True
        self._task = asyncio.create_task(self._heartbeat_loop())
        
        logger.info(f"心跳系统已启动: {self.agent_id}, 间隔: {self.interval}s")
    
    async def stop(self) -> None:
        """停止心跳系统"""
        if not self._running:
            logger.warning(f"心跳系统未运行: {self.agent_id}")
            return
        
        logger.info(f"正在停止心跳系统: {self.agent_id}")
        
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        logger.info(f"心跳系统已停止: {self.agent_id}")
    
    async def _heartbeat_loop(self) -> None:
        """心跳循环"""
        logger.info(f"心跳循环启动: {self.agent_id}")
        
        while self._running:
            try:
                # 检查是否在活动时间内
                if self._is_active_time():
                    # 执行心跳检查
                    report = await self._perform_heartbeat()
                    
                    # 保存报告
                    self._reports.append(report)
                    if len(self._reports) > self._max_reports:
                        self._reports.pop(0)
                    
                    # 记录日志
                    logger.info(f"心跳报告: {self.agent_id}, 状态: {report.status}")
                    
                    # 如果状态异常，记录警告
                    if report.status != "healthy":
                        logger.warning(f"心跳异常: {self.agent_id}, {report.message}")
                
                # 等待下一次心跳
                await asyncio.sleep(self.interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"心跳循环错误: {e}", exc_info=True)
                await asyncio.sleep(60)  # 错误后等待1分钟
        
        logger.info(f"心跳循环停止: {self.agent_id}")
    
    def _is_active_time(self) -> bool:
        """检查是否在活动时间内"""
        now = datetime.now().time()
        
        try:
            start_time = time.fromisoformat(self.active_hours["start"])
            end_time = time.fromisoformat(self.active_hours["end"])
            
            return start_time <= now <= end_time
        except Exception as e:
            logger.error(f"解析活动时间失败: {e}")
            return True  # 默认总是活动
    
    async def _perform_heartbeat(self) -> HeartbeatReport:
        """执行心跳检查"""
        # 收集指标
        metrics = await self._collect_metrics()
        
        # 执行检查清单
        checklist_results = await self._check_checklist()
        
        # 判断状态
        status = "healthy"
        message = None
        
        # 检查清单失败项
        failed_checks = [k for k, v in checklist_results.items() if not v]
        if failed_checks:
            status = "warning"
            message = f"检查失败: {', '.join(failed_checks)}"
        
        # 检查指标异常
        if metrics.get("error_rate", 0) > 0.1:
            status = "error"
            message = "错误率过高"
        
        return HeartbeatReport(
            agent_id=self.agent_id,
            timestamp=datetime.now(),
            status=status,
            metrics=metrics,
            checklist=checklist_results,
            message=message
        )
    
    async def _collect_metrics(self) -> Dict[str, Any]:
        """收集指标"""
        metrics = {}
        
        for name, collector in self._metric_collectors.items():
            try:
                if asyncio.iscoroutinefunction(collector):
                    value = await collector()
                else:
                    value = await asyncio.to_thread(collector)
                
                metrics[name] = value
            except Exception as e:
                logger.error(f"收集指标失败: {name}, 错误: {e}")
                metrics[name] = None
        
        return metrics
    
    async def _check_checklist(self) -> Dict[str, bool]:
        """执行检查清单"""
        results = {}
        
        for item, description in self._checklist.items():
            # 这里简化处理，实际应该执行具体的检查逻辑
            results[item] = True
        
        return results
    
    async def _load_checklist(self) -> None:
        """加载检查清单"""
        try:
            if not self.checklist_file or not self.checklist_file.exists():
                return
            
            content = self.checklist_file.read_text(encoding="utf-8")
            
            # 解析 Markdown 格式的检查清单
            for line in content.split("\n"):
                line = line.strip()
                if line.startswith("- [ ]") or line.startswith("- [x]"):
                    item = line[5:].strip()
                    if item:
                        self._checklist[item] = item
            
            logger.info(f"加载检查清单: {len(self._checklist)} 项")
            
        except Exception as e:
            logger.error(f"加载检查清单失败: {e}")
    
    def register_metric_collector(self, name: str, collector: Any) -> None:
        """
        注册指标收集器
        
        Args:
            name: 指标名称
            collector: 收集器函数
        """
        self._metric_collectors[name] = collector
        logger.debug(f"注册指标收集器: {name}")
    
    def unregister_metric_collector(self, name: str) -> bool:
        """
        注销指标收集器
        
        Args:
            name: 指标名称
            
        Returns:
            是否成功
        """
        if name in self._metric_collectors:
            del self._metric_collectors[name]
            logger.debug(f"注销指标收集器: {name}")
            return True
        return False
    
    def get_latest_report(self) -> Optional[HeartbeatReport]:
        """
        获取最新的心跳报告
        
        Returns:
            心跳报告或 None
        """
        if self._reports:
            return self._reports[-1]
        return None
    
    def get_reports(self, limit: int = 10) -> List[HeartbeatReport]:
        """
        获取心跳报告历史
        
        Args:
            limit: 返回数量
            
        Returns:
            心跳报告列表
        """
        return self._reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        status_counts = {}
        for report in self._reports:
            status = report.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "agent_id": self.agent_id,
            "interval": self.interval,
            "report_count": len(self._reports),
            "status_counts": status_counts,
            "is_running": self._running,
            "metric_collectors": len(self._metric_collectors)
        }
    
    def is_running(self) -> bool:
        """
        检查心跳系统是否运行
        
        Returns:
            是否运行
        """
        return self._running
    
    def __repr__(self) -> str:
        status = "运行中" if self._running else "已停止"
        return f"HeartbeatSystem(agent={self.agent_id}, status={status})"
