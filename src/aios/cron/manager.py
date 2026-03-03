"""
Cron 任务管理器 - 提供任务管理的统一接口
"""

import json
import logging
from pathlib import Path
from typing import List, Optional, Callable, Awaitable, Dict
from datetime import datetime
import uuid

from .models import CronTask, TaskExecutionResult
from .scheduler import CronScheduler
from .executor import TaskExecutor
from .history import TaskHistory

logger = logging.getLogger(__name__)


class CronManager:
    """Cron 任务管理器"""
    
    def __init__(
        self,
        agent_id: str,
        agent_callback: Callable[[str], Awaitable[str]],
        workspace_path: Path,
        notification_callback: Optional[Callable[[str, TaskExecutionResult], Awaitable[None]]] = None
    ):
        """
        初始化任务管理器
        
        Args:
            agent_id: 代理 ID
            agent_callback: 代理回调函数
            workspace_path: 工作空间路径
            notification_callback: 通知回调函数
        """
        self.agent_id = agent_id
        self.workspace_path = Path(workspace_path)
        self.config_file = self.workspace_path / "CRON_TASKS.json"
        self.history_file = self.workspace_path / "CRON_HISTORY.jsonl"
        
        # 确保目录存在
        self.workspace_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化组件
        self.scheduler = CronScheduler()
        self.executor = TaskExecutor(agent_callback, notification_callback)
        self.history = TaskHistory(self.history_file)
        
        # 设置调度器回调
        self.scheduler.set_task_callback(self._on_task_triggered)
        
        # 任务缓存
        self._tasks: Dict[str, CronTask] = {}
    
    async def initialize(self) -> None:
        """初始化管理器，加载配置并启动调度器"""
        try:
            # 加载任务配置
            await self._load_config()
            
            # 启动调度器
            await self.scheduler.start()
            
            logger.info(f"CronManager initialized for agent {self.agent_id}")
            
        except Exception as e:
            logger.error(f"Failed to initialize CronManager: {e}")
            raise
    
    async def shutdown(self) -> None:
        """关闭管理器"""
        try:
            await self.scheduler.stop()
            logger.info(f"CronManager shut down for agent {self.agent_id}")
        except Exception as e:
            logger.error(f"Failed to shutdown CronManager: {e}")
    
    async def add_task(
        self,
        schedule: str,
        prompt: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        **kwargs
    ) -> CronTask:
        """
        添加任务
        
        Args:
            schedule: Cron 表达式
            prompt: 任务提示
            name: 任务名称
            description: 任务描述
            **kwargs: 其他任务配置
            
        Returns:
            创建的任务
        """
        # 生成任务 ID
        task_id = kwargs.get('task_id', str(uuid.uuid4()))
        
        # 创建任务
        task = CronTask(
            task_id=task_id,
            schedule=schedule,
            prompt=prompt,
            name=name,
            description=description,
            **{k: v for k, v in kwargs.items() if k != 'task_id'}
        )
        
        # 添加到缓存
        self._tasks[task_id] = task
        
        # 添加到调度器
        self.scheduler.add_task(task)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"Added task {task_id}: {name or task_id}")
        return task
    
    async def update_task(self, task_id: str, **updates) -> CronTask:
        """
        更新任务
        
        Args:
            task_id: 任务 ID
            **updates: 要更新的字段
            
        Returns:
            更新后的任务
        """
        if task_id not in self._tasks:
            raise ValueError(f"Task {task_id} not found")
        
        task = self._tasks[task_id]
        
        # 更新字段
        for key, value in updates.items():
            if hasattr(task, key):
                setattr(task, key, value)
        
        task.updated_at = datetime.utcnow()
        
        # 更新调度器
        self.scheduler.update_task(task)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"Updated task {task_id}")
        return task
    
    async def delete_task(self, task_id: str) -> None:
        """
        删除任务
        
        Args:
            task_id: 任务 ID
        """
        if task_id not in self._tasks:
            raise ValueError(f"Task {task_id} not found")
        
        # 从缓存移除
        del self._tasks[task_id]
        
        # 从调度器移除
        self.scheduler.remove_task(task_id)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"Deleted task {task_id}")
    
    async def get_task(self, task_id: str) -> Optional[CronTask]:
        """
        获取任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            任务对象，如果不存在则返回 None
        """
        return self._tasks.get(task_id)
    
    async def list_tasks(self, enabled_only: bool = False) -> List[CronTask]:
        """
        列出所有任务
        
        Args:
            enabled_only: 是否只返回启用的任务
            
        Returns:
            任务列表
        """
        tasks = list(self._tasks.values())
        if enabled_only:
            tasks = [t for t in tasks if t.enabled]
        return tasks
    
    async def enable_task(self, task_id: str) -> None:
        """
        启用任务
        
        Args:
            task_id: 任务 ID
        """
        await self.update_task(task_id, enabled=True)
    
    async def disable_task(self, task_id: str) -> None:
        """
        禁用任务
        
        Args:
            task_id: 任务 ID
        """
        await self.update_task(task_id, enabled=False)
    
    async def get_task_history(
        self,
        task_id: Optional[str] = None,
        limit: int = 100
    ) -> List[TaskExecutionResult]:
        """
        获取任务执行历史
        
        Args:
            task_id: 任务 ID（可选）
            limit: 返回记录数量限制
            
        Returns:
            执行结果列表
        """
        return await self.history.get_history(task_id=task_id, limit=limit)
    
    async def get_task_stats(self, task_id: str) -> dict:
        """
        获取任务统计信息
        
        Args:
            task_id: 任务 ID
            
        Returns:
            统计信息字典
        """
        return await self.history.get_task_stats(task_id)
    
    async def get_next_run(self, task_id: str) -> Optional[datetime]:
        """
        获取任务的下次执行时间
        
        Args:
            task_id: 任务 ID
            
        Returns:
            下次执行时间
        """
        return self.scheduler.get_next_run(task_id)
    
    async def _on_task_triggered(self, task: CronTask) -> None:
        """任务触发回调"""
        try:
            # 执行任务
            result = await self.executor.execute(task)
            
            # 记录历史
            await self.history.record(result)
            
        except Exception as e:
            logger.error(f"Error executing task {task.task_id}: {e}")
    
    async def _load_config(self) -> None:
        """加载任务配置"""
        try:
            if not self.config_file.exists():
                logger.info("No config file found, starting with empty task list")
                return
            
            with open(self.config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 加载任务
            for task_data in data.get('tasks', []):
                try:
                    task = CronTask.from_dict(task_data)
                    self._tasks[task.task_id] = task
                    
                    # 添加到调度器
                    if task.enabled:
                        self.scheduler.add_task(task)
                        
                except Exception as e:
                    logger.error(f"Failed to load task: {e}")
            
            logger.info(f"Loaded {len(self._tasks)} tasks from config")
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
    
    async def _save_config(self) -> None:
        """保存任务配置"""
        try:
            data = {
                'version': '1.0',
                'agent_id': self.agent_id,
                'tasks': [task.to_dict() for task in self._tasks.values()]
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.debug("Saved config")
            
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
