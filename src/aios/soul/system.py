"""
SOUL 系统 - 协调各组件的主系统
"""

import logging
from pathlib import Path
from typing import Optional, Callable
import time

from .models import Soul, SoulConfig
from .loader import SoulLoader, SoulLoadError, SoulParseError
from .validator import SoulValidator
from .cache import SoulCache
from .watcher import FileWatcher

logger = logging.getLogger(__name__)


class SoulSystem:
    """SOUL 系统"""
    
    def __init__(self, config: SoulConfig):
        """
        初始化 SOUL 系统
        
        Args:
            config: SOUL 配置
        """
        self.config = config
        self.validator = SoulValidator(max_length=config.max_length)
        self.cache = SoulCache()
        self.watcher = FileWatcher(callback=self._on_soul_changed)
        self._enabled = config.enabled
        
        # 统计信息
        self.load_count = 0
        self.reload_count = 0
        self.validation_failures = 0
        self.cache_hits = 0
        self.cache_misses = 0
    
    async def load_soul(
        self,
        agent_id: str,
        workspace_path: Path
    ) -> Optional[Soul]:
        """
        加载代理的 SOUL
        
        Args:
            agent_id: 代理 ID
            workspace_path: 工作空间路径
            
        Returns:
            Soul 对象或 None
        """
        if not self._enabled:
            logger.debug("SOUL 系统已禁用")
            return None
        
        start_time = time.time()
        
        try:
            # 检查缓存
            soul_file = workspace_path / self.config.default_path
            
            if soul_file.exists():
                file_mtime = soul_file.stat().st_mtime
                
                if self.cache.is_valid(agent_id, file_mtime):
                    soul = await self.cache.get(agent_id)
                    if soul:
                        self.cache_hits += 1
                        logger.debug(f"使用缓存的 SOUL: {agent_id}")
                        return soul
            
            self.cache_misses += 1
            
            # 加载 SOUL
            loader = SoulLoader(workspace_path)
            soul = await loader.load()
            
            if not soul:
                logger.info(f"SOUL 文件不存在: {agent_id}")
                return None
            
            # 验证 SOUL
            result = self.validator.validate(soul)
            
            if not result.is_valid:
                self.validation_failures += 1
                logger.warning(
                    f"SOUL 验证失败: {agent_id}, "
                    f"错误: {result.errors}"
                )
                return None
            
            if result.warnings:
                logger.warning(
                    f"SOUL 验证警告: {agent_id}, "
                    f"警告: {result.warnings}"
                )
            
            # 缓存 SOUL
            if soul_file.exists():
                file_mtime = soul_file.stat().st_mtime
                await self.cache.set(agent_id, soul, file_mtime)
            
            # 启动文件监控
            if self.config.hot_reload and soul_file.exists():
                await self.watcher.watch(agent_id, soul_file)
            
            self.load_count += 1
            duration = time.time() - start_time
            
            logger.info(
                f"成功加载 SOUL: {agent_id}, "
                f"耗时: {duration:.3f}s"
            )
            
            if duration > 0.1:
                logger.warning(
                    f"SOUL 加载耗时过长: {agent_id}, "
                    f"time={duration:.3f}s"
                )
            
            return soul
            
        except (SoulLoadError, SoulParseError) as e:
            logger.error(f"加载 SOUL 失败: {agent_id}, 错误: {e}")
            return None
        except Exception as e:
            logger.error(
                f"SOUL 系统未知错误: {agent_id}, 错误: {e}",
                exc_info=True
            )
            return None
    
    async def reload_soul(
        self,
        agent_id: str,
        workspace_path: Path
    ) -> Optional[Soul]:
        """
        重新加载 SOUL
        
        Args:
            agent_id: 代理 ID
            workspace_path: 工作空间路径
            
        Returns:
            Soul 对象或 None
        """
        logger.info(f"重新加载 SOUL: {agent_id}")
        
        # 使缓存失效
        await self.cache.invalidate(agent_id)
        
        # 重新加载
        self.reload_count += 1
        return await self.load_soul(agent_id, workspace_path)
    
    def inject_to_prompt(
        self,
        soul: Optional[Soul],
        base_prompt: str
    ) -> str:
        """
        将 SOUL 注入到系统提示
        
        Args:
            soul: Soul 对象
            base_prompt: 基础系统提示
            
        Returns:
            注入后的系统提示
        """
        if not soul:
            return base_prompt
        
        # 生成 SOUL 提示
        soul_prompt = soul.to_prompt()
        
        # 组合提示（SOUL 在前）
        combined = f"{soul_prompt}\n\n---\n\n{base_prompt}"
        
        return combined
    
    async def _on_soul_changed(self, agent_id: str, file_path: Path):
        """SOUL 文件变化回调"""
        logger.info(f"SOUL 文件已变化: {agent_id}, path={file_path}")
        
        # 使缓存失效
        await self.cache.invalidate(agent_id)
        
        logger.info(f"SOUL 缓存已失效: {agent_id}，下次使用时将重新加载")
    
    async def shutdown(self):
        """关闭 SOUL 系统"""
        await self.watcher.stop()
        await self.cache.clear()
        logger.info("SOUL 系统已关闭")
    
    async def get_stats(self) -> dict:
        """获取统计信息"""
        cache_stats = await self.cache.get_stats()
        
        return {
            'enabled': self._enabled,
            'load_count': self.load_count,
            'reload_count': self.reload_count,
            'validation_failures': self.validation_failures,
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'cache_hit_rate': (
                self.cache_hits / (self.cache_hits + self.cache_misses)
                if (self.cache_hits + self.cache_misses) > 0
                else 0
            ),
            'cache': cache_stats
        }
