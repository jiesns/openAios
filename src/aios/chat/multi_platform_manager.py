"""
多平台聊天管理器

统一管理多个聊天平台的适配器。
"""

import asyncio
import logging
from typing import Dict, Optional, List
from pathlib import Path

from ..adapters.base import BaseAdapter
from ..adapters.telegram_adapter import TelegramAdapter
from ..adapters.discord_adapter import DiscordAdapter
from ..adapters.wechat_adapter import WeChatAdapter
from ..adapters.http_adapter import HTTPAdapter
from ..proactive.reminder_system import ReminderSystem

logger = logging.getLogger(__name__)


class MultiPlatformManager:
    """多平台聊天管理器"""
    
    def __init__(self, agent_callback, config: Dict, data_dir: Path):
        """
        初始化多平台管理器
        
        Args:
            agent_callback: 代理回调函数
            config: 配置字典
            data_dir: 数据目录
        """
        self.agent_callback = agent_callback
        self.config = config
        self.data_dir = data_dir
        
        self.adapters: Dict[str, BaseAdapter] = {}
        self.reminder_system: Optional[ReminderSystem] = None
        self._running = False
    
    async def start(self):
        """启动所有平台"""
        if self._running:
            return
        
        logger.info("🚀 启动多平台聊天管理器...")
        
        # 初始化提醒系统
        self.reminder_system = ReminderSystem(
            self.data_dir / "reminders",
            self._send_notification
        )
        await self.reminder_system.start()
        
        # 启动各个平台
        await self._start_platforms()
        
        self._running = True
        logger.info("✅ 多平台聊天管理器启动成功")
        logger.info(f"📱 已启用平台: {', '.join(self.adapters.keys())}")
    
    async def _start_platforms(self):
        """启动各个平台"""
        platforms_config = self.config.get('platforms', {})
        
        # Telegram
        if platforms_config.get('telegram', {}).get('enabled'):
            await self._start_telegram(platforms_config['telegram'])
        
        # Discord
        if platforms_config.get('discord', {}).get('enabled'):
            await self._start_discord(platforms_config['discord'])
        
        # 微信
        if platforms_config.get('wechat', {}).get('enabled'):
            await self._start_wechat(platforms_config['wechat'])
        
        # HTTP (Web)
        if platforms_config.get('http', {}).get('enabled'):
            await self._start_http(platforms_config['http'])
    
    async def _start_telegram(self, config: Dict):
        """启动 Telegram"""
        try:
            bot_token = config.get('bot_token')
            if not bot_token:
                logger.warning("⚠️ Telegram bot_token 未配置")
                return
            
            adapter = TelegramAdapter(self.agent_callback, bot_token)
            await adapter.start()
            self.adapters['telegram'] = adapter
            logger.info("✅ Telegram 平台已启动")
            
        except Exception as e:
            logger.error(f"❌ Telegram 启动失败: {e}")
    
    async def _start_discord(self, config: Dict):
        """启动 Discord"""
        try:
            bot_token = config.get('bot_token')
            if not bot_token:
                logger.warning("⚠️ Discord bot_token 未配置")
                return
            
            adapter = DiscordAdapter(self.agent_callback, bot_token)
            await adapter.start()
            self.adapters['discord'] = adapter
            logger.info("✅ Discord 平台已启动")
            
        except Exception as e:
            logger.error(f"❌ Discord 启动失败: {e}")
    
    async def _start_wechat(self, config: Dict):
        """启动微信"""
        try:
            adapter = WeChatAdapter(self.agent_callback)
            await adapter.start()
            self.adapters['wechat'] = adapter
            logger.info("✅ 微信平台已启动")
            
        except Exception as e:
            logger.error(f"❌ 微信启动失败: {e}")
    
    async def _start_http(self, config: Dict):
        """启动 HTTP"""
        try:
            host = config.get('host', '0.0.0.0')
            port = config.get('port', 18080)
            
            adapter = HTTPAdapter(self.agent_callback, host=host, port=port)
            await adapter.start()
            self.adapters['http'] = adapter
            logger.info(f"✅ HTTP 平台已启动 (http://{host}:{port})")
            
        except Exception as e:
            logger.error(f"❌ HTTP 启动失败: {e}")
    
    async def stop(self):
        """停止所有平台"""
        if not self._running:
            return
        
        logger.info("🛑 停止多平台聊天管理器...")
        
        # 停止提醒系统
        if self.reminder_system:
            await self.reminder_system.stop()
        
        # 停止所有适配器
        for name, adapter in self.adapters.items():
            try:
                await adapter.stop()
                logger.info(f"✅ {name} 平台已停止")
            except Exception as e:
                logger.error(f"❌ 停止 {name} 失败: {e}")
        
        self.adapters.clear()
        self._running = False
        logger.info("✅ 多平台聊天管理器已停止")
    
    async def send_message(
        self,
        platform: str,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息到指定平台
        
        Args:
            platform: 平台名称
            user_id: 用户 ID
            content: 消息内容
            
        Returns:
            是否发送成功
        """
        adapter = self.adapters.get(platform)
        if not adapter:
            logger.error(f"❌ 平台 {platform} 未启动")
            return False
        
        return await adapter.send_message(user_id, content, **kwargs)
    
    async def _send_notification(
        self,
        platform: str,
        user_id: str,
        title: str,
        message: str
    ):
        """发送通知（内部使用）"""
        adapter = self.adapters.get(platform)
        if not adapter:
            logger.error(f"❌ 平台 {platform} 未启动")
            return
        
        if hasattr(adapter, 'send_notification'):
            await adapter.send_notification(user_id, title, message)
        else:
            # 降级为普通消息
            notification = f"🔔 {title}\n\n{message}"
            await adapter.send_message(user_id, notification)
    
    def add_reminder(
        self,
        user_id: str,
        platform: str,
        title: str,
        message: str,
        trigger_time,
        repeat: Optional[str] = None
    ) -> str:
        """添加提醒"""
        if not self.reminder_system:
            raise RuntimeError("提醒系统未启动")
        
        return self.reminder_system.add_reminder(
            user_id, platform, title, message, trigger_time, repeat
        )
    
    def remove_reminder(self, reminder_id: str) -> bool:
        """删除提醒"""
        if not self.reminder_system:
            return False
        
        return self.reminder_system.remove_reminder(reminder_id)
    
    def get_user_reminders(self, user_id: str, platform: str):
        """获取用户的提醒"""
        if not self.reminder_system:
            return []
        
        return self.reminder_system.get_user_reminders(user_id, platform)
    
    def get_active_platforms(self) -> List[str]:
        """获取活跃的平台列表"""
        return list(self.adapters.keys())
    
    def is_platform_active(self, platform: str) -> bool:
        """检查平台是否活跃"""
        return platform in self.adapters and self.adapters[platform].is_running()
