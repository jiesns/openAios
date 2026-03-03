"""
任务执行器

负责异步执行任务并处理超时、重试等逻辑。
"""

import asyncio
import logging
import time
from typing import Callable, Awaitable, Optional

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
            task: Cron 任务
            
        Returns:
            执行结果
        """
        from datetime import datetime
        
        execution_time = datetime.now()
        retry_count = 0
        
        logger.info(f"开始执行任务 {task.task_id} ({task.name or 'unnamed'})")
        
        # 尝试执行任务（包括重试）
        while retry_count <= task.max_retries:
            start_time = time.time()
            
            try:
                # 执行任务（带超时）
                result = await asyncio.wait_for(
                    self.agent_callback(task.prompt),
                    timeout=task.timeout
                )
                
                duration = time.time() - start_time
                
                # 成功执行
                execution_result = TaskExecutionResult(
                    task_id=task.task_id,
                    execution_time=execution_time,
                    status=TaskStatus.SUCCESS,
                    result=result,
                    retry_count=retry_count,
                    duration=duration
                )
                
                logger.info(
                    f"任务 {task.task_id} 执行成功 "
                    f"(耗时: {duration:.2f}s, 重试: {retry_count})"
                )
                
                # 发送成功通知
                if task.notify_on_success and self.notification_callback:
                    await self._send_notification(task.task_id, execution_result)
                
                return execution_result
                
            except asyncio.TimeoutError:
                duration = time.time() - start_time
                
                logger.warning(
                    f"任务 {task.task_id} 执行超时 "
                    f"(超时: {task.timeout}s, 重试: {retry_count}/{task.max_retries})"
                )
                
                # 如果还有重试机会，继续重试
                if retry_count < task.max_retries:
                    retry_count += 1
                    await asyncio.sleep(task.retry_delay)
                    continue
                
                # 超时失败
                execution_result = TaskExecutionResult(
                    task_id=task.task_id,
                    execution_time=execution_time,
                    status=TaskStatus.TIMEOUT,
                    error=f"任务执行超时 ({task.timeout}s)",
                    retry_count=retry_count,
                    duration=duration
                )
                
                # 发送失败通知
                if task.notify_on_failure and self.notification_callback:
                    await self._send_notification(task.task_id, execution_result)
                
                return execution_result
                
            except Exception as e:
                duration = time.time() - start_time
                
                logger.error(
                    f"任务 {task.task_id} 执行失败: {e} "
                    f"(重试: {retry_count}/{task.max_retries})",
                    exc_info=True
                )
                
                # 如果还有重试机会，继续重试
                if retry_count < task.max_retries:
                    retry_count += 1
                    await asyncio.sleep(task.retry_delay)
                    continue
                
                # 执行失败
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
    
    async def _send_notification(self, task_id: str, result: TaskExecutionResult):
        """
        发送通知
        
        Args:
            task_id: 任务 ID
            result: 执行结果
        """
        try:
            if self.notification_callback:
                await self.notification_callback(task_id, result)
        except Exception as e:
            logger.error(f"发送通知失败: {e}", exc_info=True)
