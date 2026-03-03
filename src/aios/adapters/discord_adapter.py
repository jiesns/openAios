"""
Discord 适配器

支持通过 Discord Bot 与用户交互。
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from .base import BaseAdapter, AdapterMessage

logger = logging.getLogger(__name__)


class DiscordAdapter(BaseAdapter):
    """Discord 适配器"""
    
    def __init__(self, agent_callback, bot_token: str, **kwargs):
        """
        初始化 Discord 适配器
        
        Args:
            agent_callback: 代理回调函数
            bot_token: Discord Bot Token
        """
        super().__init__(agent_callback, **kwargs)
        self.bot_token = bot_token
        self.client = None
    
    @property
    def platform_name(self) -> str:
        return "discord"
    
    async def start(self) -> None:
        """启动 Discord Bot"""
        try:
            import discord
            from discord.ext import commands
            
            logger.info("🚀 启动 Discord 适配器...")
            
            # 创建 Bot
            intents = discord.Intents.default()
            intents.message_content = True
            intents.members = True
            
            self.client = commands.Bot(
                command_prefix='!',
                intents=intents
            )
            
            # 注册事件
            @self.client.event
            async def on_ready():
                logger.info(f"✅ Discord Bot 已登录: {self.client.user}")
                self._running = True
            
            @self.client.event
            async def on_message(message):
                # 忽略自己的消息
                if message.author == self.client.user:
                    return
                
                # 忽略其他 Bot
                if message.author.bot:
                    return
                
                await self._handle_message(message)
            
            # 启动 Bot（非阻塞）
            asyncio.create_task(self.client.start(self.bot_token))
            
            # 等待启动完成
            await asyncio.sleep(2)
            
            logger.info("✅ Discord 适配器启动成功")
            
        except ImportError:
            logger.error("❌ 请安装 discord.py: pip install discord.py")
            raise
        except Exception as e:
            logger.error(f"❌ Discord 适配器启动失败: {e}")
            raise
    
    async def stop(self) -> None:
        """停止 Discord Bot"""
        if self.client:
            logger.info("🛑 停止 Discord 适配器...")
            await self.client.close()
            self._running = False
            logger.info("✅ Discord 适配器已停止")
    
    async def _handle_message(self, message) -> None:
        """处理 Discord 消息"""
        user_id = str(message.author.id)
        username = message.author.name
        content = message.content
        
        logger.info(f"📨 收到消息 [{username}]: {content}")
        
        # 创建消息对象
        adapter_message = AdapterMessage(
            user_id=user_id,
            content=content,
            platform=self.platform_name,
            channel_id=str(message.channel.id),
            message_id=str(message.id),
            metadata={
                'username': username,
                'guild_id': str(message.guild.id) if message.guild else None,
                'channel_name': message.channel.name
            }
        )
        
        # 显示"正在输入..."
        async with message.channel.typing():
            # 处理消息
            try:
                response = await self.agent_callback(
                    adapter_message.user_id,
                    adapter_message.content,
                    adapter_message.platform
                )
                
                # 发送响应
                await message.reply(response)
                logger.info(f"✅ 响应已发送到 Discord 用户 {username}")
                
            except Exception as e:
                logger.error(f"❌ 处理消息失败: {e}")
                await message.reply("抱歉，处理您的消息时出错了。")
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息到 Discord
        
        Args:
            user_id: Discord 用户 ID
            content: 消息内容
            **kwargs: 额外参数（如 embed）
        """
        try:
            user = await self.client.fetch_user(int(user_id))
            
            if kwargs.get('embed'):
                await user.send(content, embed=kwargs['embed'])
            else:
                await user.send(content)
            
            logger.info(f"✅ 消息已发送到 Discord 用户 {user_id}")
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
        发送通知（使用 Embed）
        
        Args:
            user_id: 用户 ID
            title: 通知标题
            message: 通知内容
        """
        try:
            import discord
            
            embed = discord.Embed(
                title=f"🔔 {title}",
                description=message,
                color=discord.Color.blue()
            )
            
            return await self.send_message(user_id, "", embed=embed)
            
        except Exception as e:
            logger.error(f"❌ 发送通知失败: {e}")
            return False
