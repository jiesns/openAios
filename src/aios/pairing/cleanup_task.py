"""配对系统自动清理任务"""

import asyncio
import logging
from typing import Optional

from .system import PairingSystem

logger = logging.getLogger(__name__)


class PairingCleanupTask:
    """配对系统自动清理任务
    
    定期清理过期的配对请求。
    """
    
    def __init__(
        self,
        pairing_system: PairingSystem,
        interval_seconds: int = 3600
    ):
        """初始化清理任务
        
        Args:
            pairing_system: 配对系统实例
            interval_seconds: 清理间隔（秒），默认 3600（1 小时）
        """
        self.pairing_system = pairing_system
        self.interval_seconds = interval_seconds
        self._task: Optional[asyncio.Task] = None
        self._running = False
    
    async def start(self) -> None:
        """启动清理任务"""
        if self._running:
            logger.warning("清理任务已经在运行")
            return
        
        self._running = True
        self._task = asyncio.create_task(self._cleanup_loop())
        logger.info(f"清理任务已启动，间隔: {self.interval_seconds} 秒")
    
    async def stop(self) -> None:
        """停止清理任务"""
        if not self._running:
            return
        
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        logger.info("清理任务已停止")
    
    async def _cleanup_loop(self) -> None:
        """清理循环"""
        while self._running:
            try:
                # 等待间隔
                await asyncio.sleep(self.interval_seconds)
                
                # 执行清理
                cleaned = await self.pairing_system.cleanup_expired_requests()
                
                if cleaned > 0:
                    logger.info(f"清理了 {cleaned} 个过期的配对请求")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"清理任务出错: {e}", exc_info=True)
    
    def is_running(self) -> bool:
        """检查任务是否运行中"""
        return self._running


async def start_cleanup_task(
    pairing_system: PairingSystem,
    interval_seconds: int = 3600
) -> PairingCleanupTask:
    """启动清理任务的便捷函数
    
    Args:
        pairing_system: 配对系统实例
        interval_seconds: 清理间隔（秒）
        
    Returns:
        清理任务实例
    """
    task = PairingCleanupTask(pairing_system, interval_seconds)
    await task.start()
    return task
