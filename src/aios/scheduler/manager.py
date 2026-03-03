"""
Cron 任务管理器

提供任务管理的完整 API，协调调度器、执行器和历史记录。
"""

import json
import logging
from pathlib import Path
from typing import List, Optional, Callable, Awaitable
from datetime import datetime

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
            workspace_path: 工作区路径
            notification_callback: 通知回调函数
        """
        self.agent_id = agent_id
        self.workspace_path = workspace_path
        self.config_file = workspace_path / "CRON_TASKS.json"
        self.history_file = workspace_path / "CRON_HISTORY.jsonl"
        
        # 确保目录存在
        self.workspace_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化组件
        self.scheduler = CronScheduler()
        self.executor = TaskExecutor(agent_callback, notification_callback)
        self.history = TaskHistory(self.history_file)
        
        # 设置调度器回调
        self.scheduler.set_task_callback(self._on_task_triggered)
        
        # 任务缓存
        self._tasks: dict[str, CronTask] = {}
    
    async def _on_task_triggered(self, task: CronTask):
        """
        任务触发回调
        
        Args:
            task: 被触发的任务
        """
        try:
            # 执行任务
            result = await self.executor.execute(task)
            
            # 记录历史
            self.history.add_result(result)
            
        except Exception as e:
            logger.error(f"任务执行失败: {e}", exc_info=True)
    
    async def add_task(self, task: CronTask) -> None:
        """
        添加任务
        
        Args:
            task: Cron 任务
        """
        # 检查任务 ID 是否已存在
        if task.task_id in self._tasks:
            raise ValueError(f"任务 ID 已存在: {task.task_id}")
        
        # 设置时间戳
        task.created_at = datetime.now()
        task.updated_at = datetime.now()
        
        # 添加到缓存
        self._tasks[task.task_id] = task
        
        # 添加到调度器
        if task.enabled:
            self.scheduler.add_task(task)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"添加任务: {task.task_id} ({task.name or 'unnamed'})")
    
    async def update_task(self, task: CronTask) -> None:
        """
        更新任务
        
        Args:
            task: 更新后的任务
        """
        # 检查任务是否存在
        if task.task_id not in self._tasks:
            raise ValueError(f"任务不存在: {task.task_id}")
        
        # 保留创建时间，更新修改时间
        old_task = self._tasks[task.task_id]
        task.created_at = old_task.created_at
        task.updated_at = datetime.now()
        
        # 更新缓存
        self._tasks[task.task_id] = task
        
        # 更新调度器
        self.scheduler.update_task(task)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"更新任务: {task.task_id} ({task.name or 'unnamed'})")
    
    async def delete_task(self, task_id: str) -> None:
        """
        删除任务
        
        Args:
            task_id: 任务 ID
        """
        # 检查任务是否存在
        if task_id not in self._tasks:
            raise ValueError(f"任务不存在: {task_id}")
        
        # 从调度器移除
        self.scheduler.remove_task(task_id)
        
        # 从缓存移除
        del self._tasks[task_id]
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"删除任务: {task_id}")
    
    async def get_task(self, task_id: str) -> Optional[CronTask]:
        """
        获取任务
        
        Args:
            task_id: 任务 ID
            
        Returns:
            任务对象，如果不存在则返回 None
        """
        return self._tasks.get(task_id)
    
    async def list_tasks(self) -> List[CronTask]:
        """
        列出所有任务
        
        Returns:
            任务列表
        """
        return list(self._tasks.values())
    
    async def enable_task(self, task_id: str) -> None:
        """
        启用任务
        
        Args:
            task_id: 任务 ID
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"任务不存在: {task_id}")
        
        if task.enabled:
            logger.info(f"任务已启用: {task_id}")
            return
        
        task.enabled = True
        task.updated_at = datetime.now()
        
        # 添加到调度器
        self.scheduler.add_task(task)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"启用任务: {task_id}")
    
    async def disable_task(self, task_id: str) -> None:
        """
        禁用任务
        
        Args:
            task_id: 任务 ID
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"任务不存在: {task_id}")
        
        if not task.enabled:
            logger.info(f"任务已禁用: {task_id}")
            return
        
        task.enabled = False
        task.updated_at = datetime.now()
        
        # 从调度器移除
        self.scheduler.remove_task(task_id)
        
        # 保存配置
        await self._save_config()
        
        logger.info(f"禁用任务: {task_id}")
    
    def get_history(
        self,
        task_id: Optional[str] = None,
        limit: int = 100
    ) -> List[TaskExecutionResult]:
        """
        获取执行历史
        
        Args:
            task_id: 任务 ID，如果为 None 则返回所有任务的历史
            limit: 返回记录数限制
            
        Returns:
            执行结果列表
        """
        return self.history.get_history(task_id=task_id, limit=limit)
    
    def get_stats(self, task_id: Optional[str] = None) -> dict:
        """
        获取执行统计
        
        Args:
            task_id: 任务 ID，如果为 None 则统计所有任务
            
        Returns:
            统计信息字典
        """
        return self.history.get_stats(task_id=task_id)
    
    async def start(self) -> None:
        """启动任务管理器"""
        # 加载配置
        await self._load_config()
        
        # 启动调度器
        await self.scheduler.start()
        
        logger.info(f"任务管理器已启动 (代理: {self.agent_id}, 任务数: {len(self._tasks)})")
    
    async def stop(self) -> None:
        """停止任务管理器"""
        # 停止调度器
        await self.scheduler.stop()
        
        logger.info("任务管理器已停止")
    
    async def _load_config(self) -> None:
        """加载配置文件"""
        if not self.config_file.exists():
            logger.info("配置文件不存在，使用空配置")
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 验证版本
            version = data.get('version', '1.0')
            if version != '1.0':
                logger.warning(f"配置文件版本不匹配: {version}")
            
            # 加载任务
            tasks = data.get('tasks', [])
            for task_data in tasks:
                try:
                    task = CronTask.from_dict(task_data)
                    self._tasks[task.task_id] = task
                    
                    # 添加到调度器
                    if task.enabled:
                        self.scheduler.add_task(task)
                
                except Exception as e:
                    logger.error(f"加载任务失败: {e}", exc_info=True)
            
            logger.info(f"加载了 {len(self._tasks)} 个任务")
            
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}", exc_info=True)
    
    async def _save_config(self) -> None:
        """保存配置文件"""
        try:
            data = {
                'version': '1.0',
                'agent_id': self.agent_id,
                'tasks': [task.to_dict() for task in self._tasks.values()]
            }
            
            # 写入临时文件
            temp_file = self.config_file.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # 原子性替换
            temp_file.replace(self.config_file)
            
            logger.debug("配置文件已保存")
            
        except Exception as e:
            logger.error(f"保存配置文件失败: {e}", exc_info=True)
