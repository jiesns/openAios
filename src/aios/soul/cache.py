"""
SOUL 缓存 - 缓存已加载的 SOUL 内容
"""

import asyncio
import logging
from typing import Dict, Optional
from datetime import datetime

from .models import Soul, CachedSoul

logger = logging.getLogger(__name__)


class SoulCache:
    """SOUL 缓存"""
    
    def __init__(self, max_size: int = 100):
        """
        初始化缓存
        
        Args:
            max_size: 最大缓存数量
        """
        self._cache: Dict[str, CachedSoul] = {}
        self._lock = asyncio.Lock()
        self.max_size = max_size
    
    async def get(self, agent_id: str) -> Optional[Soul]:
        """
        获取缓存的 SOUL
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            Soul 对象或 None
        """
        async with self._lock:
            cached = self._cache.get(agent_id)
            if cached:
                logger.debug(f"缓存命中: {agent_id}")
                return cached.soul
            logger.debug(f"缓存未命中: {agent_id}")
            return None
    
    async def set(self, agent_id: str, soul: Soul, file_mtime: float):
        """
        设置缓存
        
        Args:
            agent_id: 代理 ID
            soul: Soul 对象
            file_mtime: 文件修改时间
        """
        async with self._lock:
            # 如果缓存已满，移除最旧的条目
            if len(self._cache) >= self.max_size and agent_id not in self._cache:
                oldest_key = min(
                    self._cache.keys(),
                    key=lambda k: self._cache[k].cached_at
                )
                del self._cache[oldest_key]
                logger.debug(f"缓存已满，移除最旧条目: {oldest_key}")
            
            self._cache[agent_id] = CachedSoul(
                soul=soul,
                file_mtime=file_mtime,
                cached_at=datetime.now()
            )
            logger.debug(f"缓存已更新: {agent_id}")
    
    async def invalidate(self, agent_id: str):
        """
        使缓存失效
        
        Args:
            agent_id: 代理 ID
        """
        async with self._lock:
            if agent_id in self._cache:
                del self._cache[agent_id]
                logger.debug(f"缓存已失效: {agent_id}")
    
    def is_valid(self, agent_id: str, file_mtime: float) -> bool:
        """
        检查缓存是否有效
        
        Args:
            agent_id: 代理 ID
            file_mtime: 文件修改时间
            
        Returns:
            缓存是否有效
        """
        cached = self._cache.get(agent_id)
        if not cached:
            return False
        
        # 检查文件是否被修改
        return cached.file_mtime == file_mtime
    
    async def clear(self):
        """清空缓存"""
        async with self._lock:
            self._cache.clear()
            logger.info("缓存已清空")
    
    async def get_stats(self) -> dict:
        """获取缓存统计信息"""
        async with self._lock:
            return {
                'size': len(self._cache),
                'max_size': self.max_size,
                'agents': list(self._cache.keys())
            }
