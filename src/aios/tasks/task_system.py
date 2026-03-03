"""
AIOS v2 任务编排系统

提供任务队列、优先级管理和依赖处理。
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Set, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"      # 等待中
    QUEUED = "queued"        # 已入队
    RUNNING = "running"      # 运行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消


class TaskPriority(Enum):
    """任务优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Task:
    """任务数据类"""
    id: str
    name: str
    handler: Callable
    parameters: Dict[str, Any] = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    dependencies: Set[str] = field(default_factory=set)  # 依赖的任务 ID
    agent_id: Optional[str] = None
    session_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 0
    timeout: Optional[int] = None  # 秒
    
    def get_execution_time(self) -> Optional[float]:
        """获取执行时间（秒）"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "priority": self.priority.value,
            "status": self.status.value,
            "dependencies": list(self.dependencies),
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "error": self.error
        }


class TaskQueue:
    """
    任务队列
    
    支持优先级排序的任务队列。
    """
    
    def __init__(self):
        """初始化任务队列"""
        self._queue: List[Task] = []
        self._lock = asyncio.Lock()
    
    async def enqueue(self, task: Task) -> None:
        """
        入队任务
        
        Args:
            task: 任务对象
        """
        async with self._lock:
            self._queue.append(task)
            # 按优先级排序（优先级高的在前）
            self._queue.sort(key=lambda t: t.priority.value, reverse=True)
            task.status = TaskStatus.QUEUED
    
    async def dequeue(self) -> Optional[Task]:
        """
        出队任务
        
        Returns:
            任务对象或 None
        """
        async with self._lock:
            if self._queue:
                return self._queue.pop(0)
            return None
    
    async def peek(self) -> Optional[Task]:
        """
        查看队首任务（不出队）
        
        Returns:
            任务对象或 None
        """
        async with self._lock:
            if self._queue:
                return self._queue[0]
            return None
    
    async def remove(self, task_id: str) -> bool:
        """
        移除任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            是否成功
        """
        async with self._lock:
            for i, task in enumerate(self._queue):
                if task.id == task_id:
                    self._queue.pop(i)
                    return True
            return False
    
    def size(self) -> int:
        """获取队列大小"""
        return len(self._queue)
    
    def is_empty(self) -> bool:
        """检查队列是否为空"""
        return len(self._queue) == 0
    
    def clear(self) -> None:
        """清空队列"""
        self._queue.clear()


class TaskSystem:
    """
    任务编排系统
    
    管理任务的创建、调度、执行和依赖处理。
    """
    
    def __init__(
        self,
        max_concurrent: int = 10,
        enable_retry: bool = True
    ):
        """
        初始化任务系统
        
        Args:
            max_concurrent: 最大并发任务数
            enable_retry: 是否启用重试
        """
        self.max_concurrent = max_concurrent
        self.enable_retry = enable_retry
        
        # 任务存储
        self._tasks: Dict[str, Task] = {}
        
        # 任务队列
        self._queue = TaskQueue()
        
        # 运行中的任务
        self._running_tasks: Dict[str, asyncio.Task] = {}
        
        # 调度器任务
        self._scheduler_task: Optional[asyncio.Task] = None
        self._running = False
        
        # 锁
        self._lock = asyncio.Lock()
    
    async def start(self) -> None:
        """启动任务系统"""
        if self._running:
            logger.warning("任务系统已在运行")
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler())
        logger.info("任务系统已启动")
    
    async def stop(self) -> None:
        """停止任务系统"""
        if not self._running:
            logger.warning("任务系统未运行")
            return
        
        logger.info("正在停止任务系统...")
        
        self._running = False
        
        # 取消调度器
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        
        # 等待运行中的任务
        if self._running_tasks:
            await asyncio.gather(*self._running_tasks.values(), return_exceptions=True)
        
        logger.info("任务系统已停止")
    
    async def create_task(
        self,
        name: str,
        handler: Callable,
        parameters: Optional[Dict[str, Any]] = None,
        priority: TaskPriority = TaskPriority.NORMAL,
        dependencies: Optional[Set[str]] = None,
        agent_id: Optional[str] = None,
        session_id: Optional[str] = None,
        max_retries: int = 0,
        timeout: Optional[int] = None
    ) -> Task:
        """
        创建任务
        
        Args:
            name: 任务名称
            handler: 任务处理函数
            parameters: 任务参数
            priority: 优先级
            dependencies: 依赖的任务 ID 集合
            agent_id: 代理 ID
            session_id: 会话 ID
            max_retries: 最大重试次数
            timeout: 超时时间（秒）
            
        Returns:
            任务对象
        """
        task_id = str(uuid.uuid4())
        
        task = Task(
            id=task_id,
            name=name,
            handler=handler,
            parameters=parameters or {},
            priority=priority,
            dependencies=dependencies or set(),
            agent_id=agent_id,
            session_id=session_id,
            max_retries=max_retries,
            timeout=timeout
        )
        
        async with self._lock:
            self._tasks[task_id] = task
        
        logger.debug(f"创建任务: {task_id} ({name})")
        
        # 如果没有依赖，直接入队
        if not task.dependencies:
            await self._queue.enqueue(task)
        
        return task
    
    async def get_task(self, task_id: str) -> Optional[Task]:
        """
        获取任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            任务对象或 None
        """
        return self._tasks.get(task_id)
    
    async def cancel_task(self, task_id: str) -> bool:
        """
        取消任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            是否成功
        """
        task = self._tasks.get(task_id)
        if not task:
            return False
        
        # 如果在队列中，移除
        if task.status == TaskStatus.QUEUED:
            await self._queue.remove(task_id)
            task.status = TaskStatus.CANCELLED
            logger.info(f"取消任务: {task_id}")
            return True
        
        # 如果正在运行，取消异步任务
        if task.status == TaskStatus.RUNNING and task_id in self._running_tasks:
            self._running_tasks[task_id].cancel()
            task.status = TaskStatus.CANCELLED
            logger.info(f"取消运行中任务: {task_id}")
            return True
        
        return False
    
    async def _scheduler(self) -> None:
        """任务调度器"""
        logger.info("任务调度器启动")
        
        while self._running:
            try:
                # 检查是否可以执行新任务
                if len(self._running_tasks) < self.max_concurrent:
                    # 从队列获取任务
                    task = await self._queue.dequeue()
                    
                    if task:
                        # 检查依赖
                        if await self._check_dependencies(task):
                            # 执行任务
                            await self._execute_task(task)
                        else:
                            # 依赖未满足，重新入队
                            await self._queue.enqueue(task)
                
                # 清理已完成的任务
                await self._cleanup_completed_tasks()
                
                # 短暂休眠
                await asyncio.sleep(0.1)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"调度器错误: {e}")
        
        logger.info("任务调度器停止")
    
    async def _check_dependencies(self, task: Task) -> bool:
        """
        检查任务依赖是否满足
        
        Args:
            task: 任务对象
            
        Returns:
            依赖是否满足
        """
        if not task.dependencies:
            return True
        
        for dep_id in task.dependencies:
            dep_task = self._tasks.get(dep_id)
            if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                return False
        
        return True
    
    async def _execute_task(self, task: Task) -> None:
        """
        执行任务
        
        Args:
            task: 任务对象
        """
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        
        # 创建异步任务
        async_task = asyncio.create_task(self._run_task(task))
        self._running_tasks[task.id] = async_task
        
        logger.debug(f"开始执行任务: {task.id} ({task.name})")
    
    async def _run_task(self, task: Task) -> None:
        """
        运行任务
        
        Args:
            task: 任务对象
        """
        try:
            # 执行任务处理函数
            if asyncio.iscoroutinefunction(task.handler):
                if task.timeout:
                    result = await asyncio.wait_for(
                        task.handler(**task.parameters),
                        timeout=task.timeout
                    )
                else:
                    result = await task.handler(**task.parameters)
            else:
                if task.timeout:
                    result = await asyncio.wait_for(
                        asyncio.to_thread(task.handler, **task.parameters),
                        timeout=task.timeout
                    )
                else:
                    result = await asyncio.to_thread(task.handler, **task.parameters)
            
            # 任务成功
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            
            logger.info(f"任务完成: {task.id} ({task.name}), 耗时: {task.get_execution_time():.2f}s")
            
            # 检查是否有依赖此任务的任务可以执行
            await self._check_dependent_tasks(task.id)
            
        except asyncio.CancelledError:
            task.status = TaskStatus.CANCELLED
            task.completed_at = datetime.now()
            logger.info(f"任务被取消: {task.id}")
            
        except asyncio.TimeoutError:
            task.error = f"任务超时: {task.timeout}s"
            
            # 重试
            if self.enable_retry and task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.PENDING
                await self._queue.enqueue(task)
                logger.warning(f"任务超时，重试 {task.retry_count}/{task.max_retries}: {task.id}")
            else:
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.now()
                logger.error(f"任务超时失败: {task.id}")
            
        except Exception as e:
            task.error = str(e)
            
            # 重试
            if self.enable_retry and task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.PENDING
                await self._queue.enqueue(task)
                logger.warning(f"任务失败，重试 {task.retry_count}/{task.max_retries}: {task.id}, 错误: {e}")
            else:
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.now()
                logger.error(f"任务失败: {task.id}, 错误: {e}")
    
    async def _check_dependent_tasks(self, completed_task_id: str) -> None:
        """
        检查依赖已完成任务的任务
        
        Args:
            completed_task_id: 已完成的任务 ID
        """
        for task in self._tasks.values():
            if (task.status == TaskStatus.PENDING and 
                completed_task_id in task.dependencies):
                # 检查所有依赖是否满足
                if await self._check_dependencies(task):
                    await self._queue.enqueue(task)
    
    async def _cleanup_completed_tasks(self) -> None:
        """清理已完成的异步任务"""
        completed_ids = []
        
        for task_id, async_task in self._running_tasks.items():
            if async_task.done():
                completed_ids.append(task_id)
        
        for task_id in completed_ids:
            del self._running_tasks[task_id]
    
    async def wait_for_task(self, task_id: str, timeout: Optional[float] = None) -> Optional[Task]:
        """
        等待任务完成
        
        Args:
            task_id: 任务 ID
            timeout: 超时时间（秒）
            
        Returns:
            任务对象或 None（超时）
        """
        task = self._tasks.get(task_id)
        if not task:
            return None
        
        start_time = asyncio.get_event_loop().time()
        
        while task.status in [TaskStatus.PENDING, TaskStatus.QUEUED, TaskStatus.RUNNING]:
            await asyncio.sleep(0.1)
            
            if timeout:
                elapsed = asyncio.get_event_loop().time() - start_time
                if elapsed >= timeout:
                    return None
        
        return task
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取任务统计信息
        
        Returns:
            统计信息
        """
        status_counts = {}
        for task in self._tasks.values():
            status = task.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "total_tasks": len(self._tasks),
            "queued_tasks": self._queue.size(),
            "running_tasks": len(self._running_tasks),
            "status_counts": status_counts,
            "max_concurrent": self.max_concurrent,
            "is_running": self._running
        }
    
    async def clear_completed_tasks(self) -> int:
        """
        清除已完成的任务
        
        Returns:
            清除的任务数量
        """
        cleared = 0
        
        async with self._lock:
            completed_ids = [
                task_id for task_id, task in self._tasks.items()
                if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]
            ]
            
            for task_id in completed_ids:
                del self._tasks[task_id]
                cleared += 1
        
        logger.info(f"清除已完成任务: {cleared} 个")
        return cleared
    
    def __repr__(self) -> str:
        return f"TaskSystem(tasks={len(self._tasks)}, running={len(self._running_tasks)}, queued={self._queue.size()})"
