"""
文件监控器 - 监控 SOUL 文件变化
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Callable, Awaitable, Any
import time

logger = logging.getLogger(__name__)


class FileWatcher:
    """文件监控器（简化版，使用轮询）"""
    
    def __init__(self, callback: Callable[[str, Path], Awaitable[None]]):
        """
        初始化监控器
        
        Args:
            callback: 文件变化回调函数
        """
        self.callback = callback
        self._watchers: Dict[str, Dict[str, Any]] = {}
        self._running = False
        self._task: asyncio.Task = None
        self._check_interval = 2.0  # 检查间隔（秒）
    
    async def watch(self, agent_id: str, file_path: Path):
        """
        监控文件
        
        Args:
            agent_id: 代理 ID
            file_path: 文件路径
        """
        if not file_path.exists():
            logger.warning(f"文件不存在，无法监控: {file_path}")
            return
        
        # 记录初始修改时间
        mtime = file_path.stat().st_mtime
        
        self._watchers[agent_id] = {
            'path': file_path,
            'mtime': mtime
        }
        
        logger.info(f"开始监控 SOUL 文件: {agent_id} -> {file_path}")
        
        # 启动监控任务（如果还没启动）
        if not self._running:
            await self.start()
    
    async def unwatch(self, agent_id: str):
        """
        停止监控
        
        Args:
            agent_id: 代理 ID
        """
        if agent_id in self._watchers:
            del self._watchers[agent_id]
            logger.info(f"停止监控: {agent_id}")
    
    async def start(self):
        """启动监控任务"""
        if self._running:
            return
        
        self._running = True
        self._task = asyncio.create_task(self._watch_loop())
        logger.info("文件监控器已启动")
    
    async def stop(self):
        """停止监控任务"""
        if not self._running:
            return
        
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        
        logger.info("文件监控器已停止")
    
    async def _watch_loop(self):
        """监控循环"""
        while self._running:
            try:
                await self._check_files()
                await asyncio.sleep(self._check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"文件监控错误: {e}")
                await asyncio.sleep(self._check_interval)
    
    async def _check_files(self):
        """检查所有监控的文件"""
        for agent_id, watcher_info in list(self._watchers.items()):
            try:
                file_path = watcher_info['path']
                old_mtime = watcher_info['mtime']
                
                if not file_path.exists():
                    logger.warning(f"监控的文件已被删除: {file_path}")
                    continue
                
                # 检查修改时间
                new_mtime = file_path.stat().st_mtime
                
                if new_mtime != old_mtime:
                    logger.info(f"检测到文件变化: {file_path}")
                    
                    # 更新修改时间
                    watcher_info['mtime'] = new_mtime
                    
                    # 调用回调
                    await self._on_file_changed(agent_id, file_path)
                    
            except Exception as e:
                logger.error(f"检查文件失败: {agent_id}, 错误: {e}")
    
    async def _on_file_changed(self, agent_id: str, file_path: Path):
        """文件变化回调"""
        try:
            await self.callback(agent_id, file_path)
        except Exception as e:
            logger.error(f"文件变化回调失败: {agent_id}, 错误: {e}")
