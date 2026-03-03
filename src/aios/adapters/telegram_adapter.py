"""
Telegram 适配器

支持通过 Telegram Bot 与用户交互。
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from .base import BaseAdapter, AdapterMessage

logger = logging.getLogger(__name__)


class TelegramAdapter(BaseAdapter):
    """Telegram 适配器"""
    
    def __init__(self, agent_callback, bot_token: str, **kwargs):
        """
        初始化 Telegram 适配器
        
        Args:
            agent_callback: 代理回调函数
            bot_token: Telegram Bot Token
        """
        super().__init__(agent_callback, **kwargs)
        self.bot_token = bot_token
        self.bot = None
        self.application = None
    
    @property
    def platform_name(self) -> str:
        return "telegram"
    
    async def start(self) -> None:
        """启动 Telegram Bot"""
        try:
            from telegram import Update
            from telegram.ext import (
                Application,
                CommandHandler,
                MessageHandler,
                filters,
                ContextTypes
            )
            
            logger.info("🚀 启动 Telegram 适配器...")
            
            # 创建应用
            self.application = Application.builder().token(self.bot_token).build()
            
            # 注册处理器
            self.application.add_handler(
                CommandHandler("start", self._handle_start)
            )
            self.application.add_handler(
                MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_text)
            )
            
            # 启动
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            self._running = True
            logger.info("✅ Telegram 适配器启动成功")
            
        except ImportError:
            logger.error("❌ 请安装 python-telegram-bot: pip install python-telegram-bot")
            raise
        except Exception as e:
            logger.error(f"❌ Telegram 适配器启动失败: {e}")
            raise
    
    async def stop(self) -> None:
        """停止 Telegram Bot"""
        if self.application:
            logger.info("🛑 停止 Telegram 适配器...")
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            self._running = False
            logger.info("✅ Telegram 适配器已停止")
    
    async def _handle_start(self, update, context) -> None:
        """处理 /start 命令"""
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name
        
        welcome_message = f"""
👋 你好 {username}！

我是 AIOS v2 智能助手，可以帮你：

📊 管理项目和任务
📚 组织知识和文档
🎓 规划学习路径
💬 智能对话交互

直接发送消息开始使用吧！
        """
        
        await update.message.reply_text(welcome_message.strip())
        logger.info(f"📱 新用户启动: {username} ({user_id})")
    
    async def _handle_text(self, update, context) -> None:
        """处理文本消息"""
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name
        content = update.message.text
        
        logger.info(f"📨 收到消息 [{username}]: {content}")
        
        # 创建消息对象
        message = AdapterMessage(
            user_id=user_id,
            content=content,
            platform=self.platform_name,
            channel_id=str(update.effective_chat.id),
            message_id=str(update.message.message_id),
            metadata={
                'username': username,
                'chat_type': update.effective_chat.type
            }
        )
        
        # 显示"正在输入..."
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # 处理消息
        await self.handle_message(message)
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息到 Telegram
        
        Args:
            user_id: Telegram 用户 ID
            content: 消息内容
            **kwargs: 额外参数（如 parse_mode）
        """
        try:
            parse_mode = kwargs.get('parse_mode', 'Markdown')
            
            await self.application.bot.send_message(
                chat_id=int(user_id),
                text=content,
                parse_mode=parse_mode
            )
            
            logger.info(f"✅ 消息已发送到 Telegram 用户 {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ 发送消息失败: {e}")
            return False
    
    async def send_notification(
        self,
        user_id: str,
        title: str,
        message: str,
        **kwargs
    ) -> bool:
        """
        发送通知
        
        Args:
            user_id: 用户 ID
            title: 通知标题
            message: 通知内容
        """
        notification = f"🔔 *{title}*\n\n{message}"
        return await self.send_message(user_id, notification, **kwargs)
