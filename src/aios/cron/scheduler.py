"""
Cron 调度器 - 负责解析 Cron 表达式并在指定时间触发任务
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Callable, Awaitable
from croniter import croniter
import pytz

from .models import CronTask

logger = logging.getLogger(__name__)


class CronScheduler:
    """Cron 调度器"""
    
    def __init__(self):
        self._tasks: Dict[str, CronTask] = {}
        self._next_run: Dict[str, datetime] = {}
        self._running: bool = False
        self._scheduler_task: Optional[asyncio.Task] = None
        self._task_callback: Optional[Callable[[CronTask], Awaitable[None]]] = None
    
    def set_task_callback(self, callback: Callable[[CronTask], Awaitable[None]]) -> None:
        """设置任务触发回调"""
        self._task_callback = callback
    
    def add_task(self, task: CronTask) -> None:
        """添加任务到调度器"""
        if not task.enabled:
            logger.info(f"Task {task.task_id} is disabled, skipping")
            return
        
        try:
            next_run = self.calculate_next_run(task)
            self._tasks[task.task_id] = task
            self._next_run[task.task_id] = next_run
            logger.info(f"Added task {task.task_id}, next run at {next_run}")
        except Exception as e:
            logger.error(f"Failed to add task {task.task_id}: {e}")
            raise
    
    def remove_task(self, task_id: str) -> None:
        """从调度器移除任务"""
        if task_id in self._tasks:
            del self._tasks[task_id]
            del self._next_run[task_id]
            logger.info(f"Removed task {task_id}")
    
    def update_task(self, task: CronTask) -> None:
        """更新任务"""
        self.remove_task(task.task_id)
        if task.enabled:
            self.add_task(task)
    
    def calculate_next_run(self, task: CronTask) -> datetime:
        """计算下次执行时间"""
        try:
            # 获取时区
            tz = pytz.timezone(task.timezone)
            now = datetime.now(tz)
            
            # 使用 croniter 计算下次执行时间
            cron = croniter(task.schedule, now)
            next_run = cron.get_next(datetime)
            
            return next_run
        except Exception as e:
            logger.error(f"Failed to calculate next run for task {task.task_id}: {e}")
            raise ValueError(f"Invalid cron expression: {task.schedule}")
    
    async def start(self) -> None:
        """启动调度器"""
        if self._running:
            logger.warning("Scheduler is already running")
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._run_scheduler())
        logger.info("Scheduler started")
    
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
        logger.info("Scheduler stopped")
    
    async def _run_scheduler(self) -> None:
        """调度器主循环"""
        while self._running:
            try:
                await self._check_and_trigger_tasks()
                await asyncio.sleep(1)  # 每秒检查一次
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                await asyncio.sleep(5)  # 出错后等待 5 秒
    
    async def _check_and_trigger_tasks(self) -> None:
        """检查并触发到期的任务"""
        now = datetime.now(pytz.UTC)
        
        for task_id, next_run in list(self._next_run.items()):
            # 转换为 UTC 进行比较
            next_run_utc = next_run.astimezone(pytz.UTC)
            
            if now >= next_run_utc:
                task = self._tasks.get(task_id)
                if task and self._task_callback:
                    logger.info(f"Triggering task {task_id}")
                    # 异步触发任务，不等待完成
                    asyncio.create_task(self._trigger_task(task))
                    
                    # 计算下次执行时间
                    try:
                        self._next_run[task_id] = self.calculate_next_run(task)
                        logger.info(f"Next run for {task_id}: {self._next_run[task_id]}")
                    except Exception as e:
                        logger.error(f"Failed to calculate next run for {task_id}: {e}")
                        self.remove_task(task_id)
    
    async def _trigger_task(self, task: CronTask) -> None:
        """触发任务执行"""
        try:
            if self._task_callback:
                await self._task_callback(task)
        except Exception as e:
            logger.error(f"Error triggering task {task.task_id}: {e}")
    
    def get_next_run(self, task_id: str) -> Optional[datetime]:
        """获取任务的下次执行时间"""
        return self._next_run.get(task_id)
    
    def list_tasks(self) -> Dict[str, CronTask]:
        """列出所有任务"""
        return self._tasks.copy()
