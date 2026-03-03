"""
微信适配器

支持通过 itchat 与微信用户交互。
注意：微信网页版 API 可能不稳定，建议使用企业微信或其他方案。
"""

import asyncio
import logging
from typing import Optional, Dict, Any
from .base import BaseAdapter, AdapterMessage

logger = logging.getLogger(__name__)


class WeChatAdapter(BaseAdapter):
    """微信适配器"""
    
    def __init__(self, agent_callback, **kwargs):
        """
        初始化微信适配器
        
        Args:
            agent_callback: 代理回调函数
        """
        super().__init__(agent_callback, **kwargs)
        self.itchat = None
        self._loop = None
    
    @property
    def platform_name(self) -> str:
        return "wechat"
    
    async def start(self) -> None:
        """启动微信 Bot"""
        try:
            import itchat
            from itchat.content import TEXT
            
            logger.info("🚀 启动微信适配器...")
            
            self.itchat = itchat
            
            # 注册消息处理器
            @itchat.msg_register(TEXT)
            def text_reply(msg):
                asyncio.create_task(self._handle_message(msg))
            
            # 登录（显示二维码）
            logger.info("📱 请扫描二维码登录微信...")
            itchat.auto_login(hotReload=True)
            
            # 在后台运行
            self._loop = asyncio.create_task(self._run_itchat())
            
            self._running = True
            logger.info("✅ 微信适配器启动成功")
            
        except ImportError:
            logger.error("❌ 请安装 itchat: pip install itchat")
            raise
        except Exception as e:
            logger.error(f"❌ 微信适配器启动失败: {e}")
            raise
    
    async def _run_itchat(self):
        """在后台运行 itchat"""
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                self.itchat.run
            )
        except Exception as e:
            logger.error(f"❌ itchat 运行错误: {e}")
    
    async def stop(self) -> None:
        """停止微信 Bot"""
        if self.itchat:
            logger.info("🛑 停止微信适配器...")
            self.itchat.logout()
            if self._loop:
                self._loop.cancel()
            self._running = False
            logger.info("✅ 微信适配器已停止")
    
    async def _handle_message(self, msg) -> None:
        """处理微信消息"""
        user_id = msg['FromUserName']
        content = msg['Text']
        
        # 获取用户信息
        user_info = self.itchat.search_friends(userName=user_id)
        username = user_info.get('NickName', 'Unknown') if user_info else 'Unknown'
        
        logger.info(f"📨 收到消息 [{username}]: {content}")
        
        # 创建消息对象
        message = AdapterMessage(
            user_id=user_id,
            content=content,
            platform=self.platform_name,
            message_id=msg.get('MsgId'),
            metadata={
                'username': username,
                'msg_type': msg.get('Type')
            }
        )
        
        # 处理消息
        try:
            response = await self.agent_callback(
                message.user_id,
                message.content,
                message.platform
            )
            
            # 发送响应
            await self.send_message(user_id, response)
            
        except Exception as e:
            logger.error(f"❌ 处理消息失败: {e}")
            await self.send_message(user_id, "抱歉，处理您的消息时出错了。")
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息到微信
        
        Args:
            user_id: 微信用户 ID
            content: 消息内容
        """
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                self.itchat.send,
                content,
                user_id
            )
            
            logger.info(f"✅ 消息已发送到微信用户 {user_id}")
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
        notification = f"🔔 {title}\n\n{message}"
        return await self.send_message(user_id, notification)
