"""
Cron 调度器

负责解析 Cron 表达式并在指定时间触发任务。
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Callable, Awaitable
from zoneinfo import ZoneInfo

from croniter import croniter

from .models import CronTask

logger = logging.getLogger(__name__)


class CronScheduler:
    """Cron 调度器"""
    
    def __init__(self):
        """初始化调度器"""
        self._tasks: Dict[str, CronTask] = {}
        self._next_run: Dict[str, datetime] = {}
        self._running: bool = False
        self._scheduler_task: Optional[asyncio.Task] = None
        self._task_callback: Optional[Callable[[CronTask], Awaitable[None]]] = None
    
    def set_task_callback(self, callback: Callable[[CronTask], Awaitable[None]]):
        """
        设置任务触发回调
        
        Args:
            callback: 任务触发时调用的回调函数
        """
        self._task_callback = callback
    
    def add_task(self, task: CronTask) -> None:
        """
        添加任务到调度器
        
        Args:
            task: Cron 任务
        """
        if not task.enabled:
            logger.info(f"任务 {task.task_id} 已禁用，跳过添加")
            return
        
        # 验证 Cron 表达式
        if not croniter.is_valid(task.schedule):
            raise ValueError(f"无效的 Cron 表达式: {task.schedule}")
        
        # 验证时区
        try:
            ZoneInfo(task.timezone)
        except Exception as e:
            raise ValueError(f"无效的时区: {task.timezone}") from e
        
        self._tasks[task.task_id] = task
        self._next_run[task.task_id] = self.calculate_next_run(task)
        
        logger.info(
            f"添加任务 {task.task_id} ({task.name or 'unnamed'}), "
            f"下次执行: {self._next_run[task.task_id]}"
        )
    
    def remove_task(self, task_id: str) -> None:
        """
        从调度器移除任务
        
        Args:
            task_id: 任务 ID
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            del self._next_run[task_id]
            logger.info(f"移除任务 {task_id}")
    
    def update_task(self, task: CronTask) -> None:
        """
        更新任务
        
        Args:
            task: 更新后的任务
        """
        self.remove_task(task.task_id)
        if task.enabled:
            self.add_task(task)
    
    def calculate_next_run(self, task: CronTask, base_time: Optional[datetime] = None) -> datetime:
        """
        计算下次执行时间
        
        Args:
            task: Cron 任务
            base_time: 基准时间，默认为当前时间
            
        Returns:
            下次执行时间
        """
        if base_time is None:
            # 使用任务时区的当前时间
            tz = ZoneInfo(task.timezone)
            base_time = datetime.now(tz)
        
        # 使用 croniter 计算下次执行时间
        cron = croniter(task.schedule, base_time)
        next_run = cron.get_next(datetime)
        
        return next_run
    
    async def _scheduler_loop(self):
        """调度器主循环"""
        logger.info("调度器启动")
        
        while self._running:
            try:
                # 检查是否有任务需要执行
                now = datetime.now()
                tasks_to_run = []
                
                for task_id, next_run in list(self._next_run.items()):
                    # 转换为任务时区进行比较
                    task = self._tasks[task_id]
                    tz = ZoneInfo(task.timezone)
                    now_in_tz = now.astimezone(tz)
                    
                    if now_in_tz >= next_run:
                        tasks_to_run.append(task)
                
                # 执行到期的任务
                for task in tasks_to_run:
                    logger.info(f"触发任务 {task.task_id} ({task.name or 'unnamed'})")
                    
                    # 调用回调函数
                    if self._task_callback:
                        asyncio.create_task(self._task_callback(task))
                    
                    # 计算下次执行时间
                    self._next_run[task.task_id] = self.calculate_next_run(task)
                    logger.info(
                        f"任务 {task.task_id} 下次执行: {self._next_run[task.task_id]}"
                    )
                
                # 休眠一段时间再检查
                await asyncio.sleep(1)  # 每秒检查一次
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"调度器错误: {e}", exc_info=True)
                await asyncio.sleep(5)  # 错误后等待 5 秒
        
        logger.info("调度器停止")
    
    async def start(self) -> None:
        """启动调度器"""
        if self._running:
            logger.warning("调度器已在运行")
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
        logger.info("调度器已启动")
    
    async def stop(self) -> None:
        """停止调度器"""
        if not self._running:
            return
        
        self._running = False
        
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
            self._scheduler_task = None
        
        logger.info("调度器已停止")
    
    def get_next_run(self, task_id: str) -> Optional[datetime]:
        """
        获取任务的下次执行时间
        
        Args:
            task_id: 任务 ID
            
        Returns:
            下次执行时间，如果任务不存在则返回 None
        """
        return self._next_run.get(task_id)
    
    def list_tasks(self) -> Dict[str, CronTask]:
        """
        列出所有任务
        
        Returns:
            任务字典
        """
        return self._tasks.copy()
