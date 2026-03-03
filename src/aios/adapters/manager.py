"""
适配器管理器

管理多个适配器的生命周期。
"""

import asyncio
import logging
from typing import Dict, Optional, Callable, Awaitable, Any

from .base import BaseAdapter

logger = logging.getLogger(__name__)


class AdapterManager:
    """适配器管理器"""
    
    def __init__(self, agent_callback: Callable[[str, str, str], Awaitable[str]]):
        """
        初始化管理器
        
        Args:
            agent_callback: 代理回调函数
        """
        self.agent_callback = agent_callback
        self.adapters: Dict[str, BaseAdapter] = {}
        self._running = False
    
    def register_adapter(self, adapter: BaseAdapter) -> None:
        """
        注册适配器
        
        Args:
            adapter: 适配器实例
        """
        platform = adapter.platform_name
        
        if platform in self.adapters:
            logger.warning(f"适配器已存在，将被替换: {platform}")
        
        self.adapters[platform] = adapter
        logger.info(f"注册适配器: {platform}")
    
    def unregister_adapter(self, platform: str) -> bool:
        """
        注销适配器
        
        Args:
            platform: 平台名称
            
        Returns:
            是否成功注销
        """
        if platform not in self.adapters:
            return False
        
        adapter = self.adapters[platform]
        
        # 不允许注销运行中的适配器
        if adapter.is_running():
            logger.warning(f"无法注销运行中的适配器: {platform}")
            return False
        
        del self.adapters[platform]
        logger.info(f"注销适配器: {platform}")
        return True
    
    async def start_all(self) -> Dict[str, bool]:
        """
        启动所有适配器
        
        Returns:
            平台名称到启动结果的映射
        """
        if self._running:
            logger.warning("适配器管理器已在运行")
            return {}
        
        logger.info(f"启动 {len(self.adapters)} 个适配器...")
        
        tasks = []
        platforms = list(self.adapters.keys())
        
        for platform in platforms:
            adapter = self.adapters[platform]
            logger.info(f"启动适配器: {platform}")
            tasks.append(self._start_adapter(platform, adapter))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 构建结果字典
        result_dict = {}
        for platform, result in zip(platforms, results):
            if isinstance(result, Exception):
                logger.error(f"适配器启动失败 ({platform}): {result}")
                result_dict[platform] = False
            else:
                logger.info(f"适配器启动成功: {platform}")
                result_dict[platform] = True
        
        self._running = True
        logger.info("所有适配器已启动")
        
        return result_dict
    
    async def _start_adapter(self, platform: str, adapter: BaseAdapter) -> None:
        """
        启动单个适配器
        
        Args:
            platform: 平台名称
            adapter: 适配器实例
        """
        try:
            await adapter.start()
        except Exception as e:
            logger.error(f"启动适配器失败 ({platform}): {e}", exc_info=True)
            raise
    
    async def stop_all(self) -> Dict[str, bool]:
        """
        停止所有适配器
        
        Returns:
            平台名称到停止结果的映射
        """
        if not self._running:
            return {}
        
        logger.info(f"停止 {len(self.adapters)} 个适配器...")
        
        tasks = []
        platforms = list(self.adapters.keys())
        
        for platform in platforms:
            adapter = self.adapters[platform]
            logger.info(f"停止适配器: {platform}")
            tasks.append(self._stop_adapter(platform, adapter))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 构建结果字典
        result_dict = {}
        for platform, result in zip(platforms, results):
            if isinstance(result, Exception):
                logger.error(f"适配器停止失败 ({platform}): {result}")
                result_dict[platform] = False
            else:
                logger.info(f"适配器停止成功: {platform}")
                result_dict[platform] = True
        
        self._running = False
        logger.info("所有适配器已停止")
        
        return result_dict
    
    async def _stop_adapter(self, platform: str, adapter: BaseAdapter) -> None:
        """
        停止单个适配器
        
        Args:
            platform: 平台名称
            adapter: 适配器实例
        """
        try:
            await adapter.stop()
        except Exception as e:
            logger.error(f"停止适配器失败 ({platform}): {e}", exc_info=True)
            raise
    
    async def start_adapter(self, platform: str) -> bool:
        """
        启动单个适配器
        
        Args:
            platform: 平台名称
            
        Returns:
            是否成功启动
        """
        if platform not in self.adapters:
            logger.warning(f"适配器不存在: {platform}")
            return False
        
        adapter = self.adapters[platform]
        
        try:
            await adapter.start()
            logger.info(f"适配器启动成功: {platform}")
            return True
        except Exception as e:
            logger.error(f"适配器启动失败 ({platform}): {e}", exc_info=True)
            return False
    
    async def stop_adapter(self, platform: str) -> bool:
        """
        停止单个适配器
        
        Args:
            platform: 平台名称
            
        Returns:
            是否成功停止
        """
        if platform not in self.adapters:
            logger.warning(f"适配器不存在: {platform}")
            return False
        
        adapter = self.adapters[platform]
        
        try:
            await adapter.stop()
            logger.info(f"适配器停止成功: {platform}")
            return True
        except Exception as e:
            logger.error(f"适配器停止失败 ({platform}): {e}", exc_info=True)
            return False
    
    def get_adapter(self, platform: str) -> Optional[BaseAdapter]:
        """
        获取适配器
        
        Args:
            platform: 平台名称
            
        Returns:
            适配器实例，如果不存在则返回 None
        """
        return self.adapters.get(platform)
    
    def list_adapters(self) -> Dict[str, bool]:
        """
        列出所有适配器及其状态
        
        Returns:
            平台名称到运行状态的映射
        """
        return {
            platform: adapter.is_running()
            for platform, adapter in self.adapters.items()
        }
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取管理器状态
        
        Returns:
            状态信息字典
        """
        adapters_status = {}
        for platform, adapter in self.adapters.items():
            adapters_status[platform] = {
                "running": adapter.is_running(),
                "platform": platform
            }
        
        return {
            "adapter_count": len(self.adapters),
            "adapters": adapters_status,
            "manager_running": self._running
        }
    
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._running
