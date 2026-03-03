"""
任务执行器 - 负责执行任务并处理超时、重试
"""

import asyncio
import logging
from datetime import datetime
from typing import Callable, Awaitable, Optional
import time

from .models import CronTask, TaskExecutionResult, TaskStatus

logger = logging.getLogger(__name__)


class TaskExecutor:
    """任务执行器"""
    
    def __init__(
        self,
        agent_callback: Callable[[str], Awaitable[str]],
        notification_callback: Optional[Callable[[str, TaskExecutionResult], Awaitable[None]]] = None
    ):
        """
        初始化执行器
        
        Args:
            agent_callback: 代理回调函数，接收提示并返回响应
            notification_callback: 通知回调函数，接收任务 ID 和执行结果
        """
        self.agent_callback = agent_callback
        self.notification_callback = notification_callback
    
    async def execute(self, task: CronTask) -> TaskExecutionResult:
        """
        执行任务
        
        Args:
            task: 要执行的任务
            
        Returns:
            任务执行结果
        """
        start_time = time.time()
        execution_time = datetime.utcnow()
        retry_count = 0
        
        logger.info(f"Executing task {task.task_id}: {task.name or task.task_id}")
        
        # 尝试执行任务（包括重试）
        while retry_count <= task.max_retries:
            try:
                # 执行任务（带超时）
                result = await asyncio.wait_for(
                    self.agent_callback(task.prompt),
                    timeout=task.timeout
                )
                
                # 执行成功
                duration = time.time() - start_time
                execution_result = TaskExecutionResult(
                    task_id=task.task_id,
                    execution_time=execution_time,
                    status=TaskStatus.SUCCESS,
                    result=result,
                    retry_count=retry_count,
                    duration=duration
                )
                
                logger.info(f"Task {task.task_id} completed successfully in {duration:.2f}s")
                
                # 发送成功通知
                if task.notify_on_success and self.notification_callback:
                    await self._send_notification(task.task_id, execution_result)
                
                return execution_result
                
            except asyncio.TimeoutError:
                # 超时
                duration = time.time() - start_time
                logger.warning(f"Task {task.task_id} timed out after {duration:.2f}s")
                
                if retry_count < task.max_retries:
                    retry_count += 1
                    logger.info(f"Retrying task {task.task_id} (attempt {retry_count}/{task.max_retries})")
                    await asyncio.sleep(task.retry_delay)
                    continue
                
                # 达到最大重试次数
                execution_result = TaskExecutionResult(
                    task_id=task.task_id,
                    execution_time=execution_time,
                    status=TaskStatus.TIMEOUT,
                    error=f"Task timed out after {task.timeout}s",
                    retry_count=retry_count,
                    duration=duration
                )
                
                # 发送失败通知
                if task.notify_on_failure and self.notification_callback:
                    await self._send_notification(task.task_id, execution_result)
                
                return execution_result
                
            except Exception as e:
                # 执行失败
                duration = time.time() - start_time
                logger.error(f"Task {task.task_id} failed: {e}")
                
                if retry_count < task.max_retries:
                    retry_count += 1
                    logger.info(f"Retrying task {task.task_id} (attempt {retry_count}/{task.max_retries})")
                    await asyncio.sleep(task.retry_delay)
                    continue
                
                # 达到最大重试次数
                execution_result = TaskExecutionResult(
                    task_id=task.task_id,
                    execution_time=execution_time,
                    status=TaskStatus.FAILURE,
                    error=str(e),
                    retry_count=retry_count,
                    duration=duration
                )
                
                # 发送失败通知
                if task.notify_on_failure and self.notification_callback:
                    await self._send_notification(task.task_id, execution_result)
                
                return execution_result
        
        # 不应该到达这里
        raise RuntimeError("Unexpected execution path")
    
    async def _send_notification(self, task_id: str, result: TaskExecutionResult) -> None:
        """发送通知"""
        try:
            if self.notification_callback:
                await self.notification_callback(task_id, result)
        except Exception as e:
            logger.error(f"Failed to send notification for task {task_id}: {e}")
