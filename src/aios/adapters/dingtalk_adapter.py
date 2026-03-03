"""
AIOS v2 钉钉适配器

通过钉钉机器人 API 集成 AIOS，适用于企业协作。
"""

import asyncio
import logging
import hmac
import hashlib
import base64
import time
from typing import Optional, List, Set, Callable, Any
from urllib.parse import quote_plus

from .base import BaseAdapter, AdapterMessage


logger = logging.getLogger(__name__)


class DingTalkAdapter(BaseAdapter):
    """
    钉钉适配器
    
    使用钉钉机器人 Webhook 和 Stream API 集成。
    
    特性:
    - 群聊机器人
    - Webhook 消息
    - Stream 模式（实时消息）
    - Markdown 消息
    - 卡片消息
    - @提及
    """
    
    def __init__(
        self,
        webhook_url: str,
        secret: str,
        agent_callback: Callable[[AdapterMessage], Any],
        app_key: Optional[str] = None,
        app_secret: Optional[str] = None,
        allowed_groups: Optional[List[str]] = None,
        **kwargs
    ):
        """
        初始化钉钉适配器
        
        Args:
            webhook_url: Webhook URL
            secret: 签名密钥
            agent_callback: 代理回调函数
            app_key: 应用 Key（Stream 模式）
            app_secret: 应用 Secret（Stream 模式）
            allowed_groups: 允许的群组 ID 列表
            **kwargs: 其他配置参数
        """
        super().__init__(agent_callback, **kwargs)
        
        self.webhook_url = webhook_url
        self.secret = secret
        self.app_key = app_key
        self.app_secret = app_secret
        self.allowed_groups: Set[str] = set(allowed_groups or [])
        
        # HTTP 客户端（延迟初始化）
        self.session = None
        self._stream_task = None
        
        logger.info(
            f"钉钉适配器已初始化: "
            f"allowed_groups={len(self.allowed_groups)}"
        )
    
    @property
    def platform_name(self) -> str:
        return "dingtalk"
    
    async def start(self) -> None:
        """启动钉钉 Bot"""
        if self._running:
            logger.warning("钉钉适配器已在运行")
            return
        
        try:
            import aiohttp
            
            logger.info("正在启动钉钉 Bot...")
            
            # 创建 HTTP 会话
            self.session = aiohttp.ClientSession()
            
            # 如果配置了 Stream 模式，启动监听
            if self.app_key and self.app_secret:
                self._stream_task = asyncio.create_task(self._stream_listen())
            
            self._running = True
            logger.info("钉钉 Bot 已启动")
            
        except ImportError:
            logger.error(
                "未安装 aiohttp 库。"
                "请运行: pip install aiohttp"
            )
            raise
        except Exception as e:
            logger.error(f"启动钉钉 Bot 失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止钉钉 Bot"""
        if not self._running:
            logger.warning("钉钉适配器未运行")
            return
        
        try:
            logger.info("正在停止钉钉 Bot...")
            
            if self._stream_task:
                self._stream_task.cancel()
                try:
                    await self._stream_task
                except asyncio.CancelledError:
                    pass
            
            if self.session:
                await self.session.close()
            
            self._running = False
            logger.info("钉钉 Bot 已停止")
            
        except Exception as e:
            logger.error(f"停止钉钉 Bot 失败: {e}", exc_info=True)
            raise
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息
        
        Args:
            user_id: 用户 ID（对于 Webhook，此参数被忽略）
            content: 消息内容
            **kwargs: 额外参数（如 at_mobiles, at_all）
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.session:
            logger.error("钉钉 Bot 未运行")
            return False
        
        try:
            # 生成签名
            timestamp, sign = self._generate_sign()
            
            # 构建 URL
            url = f"{self.webhook_url}&timestamp={timestamp}&sign={sign}"
            
            # 构建消息体
            at_mobiles = kwargs.get("at_mobiles", [])
            at_all = kwargs.get("at_all", False)
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                },
                "at": {
                    "atMobiles": at_mobiles,
                    "isAtAll": at_all
                }
            }
            
            # 发送消息
            async with self.session.post(url, json=data) as response:
                result = await response.json()
                
                if result.get("errcode") == 0:
                    logger.debug("消息已发送")
                    return True
                else:
                    logger.error(f"发送消息失败: {result}")
                    return False
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}", exc_info=True)
            return False
    
    async def send_markdown(
        self,
        title: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送 Markdown 消息
        
        Args:
            title: 标题
            content: Markdown 内容
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.session:
            logger.error("钉钉 Bot 未运行")
            return False
        
        try:
            # 生成签名
            timestamp, sign = self._generate_sign()
            
            # 构建 URL
            url = f"{self.webhook_url}&timestamp={timestamp}&sign={sign}"
            
            # 构建消息体
            at_mobiles = kwargs.get("at_mobiles", [])
            at_all = kwargs.get("at_all", False)
            
            data = {
                "msgtype": "markdown",
                "markdown": {
                    "title": title,
                    "text": content
                },
                "at": {
                    "atMobiles": at_mobiles,
                    "isAtAll": at_all
                }
            }
            
            # 发送消息
            async with self.session.post(url, json=data) as response:
                result = await response.json()
                
                if result.get("errcode") == 0:
                    logger.debug("Markdown 消息已发送")
                    return True
                else:
                    logger.error(f"发送 Markdown 消息失败: {result}")
                    return False
            
        except Exception as e:
            logger.error(f"发送 Markdown 消息失败: {e}", exc_info=True)
            return False
    
    def _generate_sign(self) -> tuple[str, str]:
        """
        生成签名
        
        Returns:
            (timestamp, sign) 元组
        """
        timestamp = str(round(time.time() * 1000))
        secret_enc = self.secret.encode('utf-8')
        string_to_sign = f'{timestamp}\n{self.secret}'
        string_to_sign_enc = string_to_sign.encode('utf-8')
        hmac_code = hmac.new(
            secret_enc,
            string_to_sign_enc,
            digestmod=hashlib.sha256
        ).digest()
        sign = quote_plus(base64.b64encode(hmac_code))
        
        return timestamp, sign
    
    async def _stream_listen(self):
        """Stream 模式监听（需要企业内部应用）"""
        try:
            # 尝试导入钉钉 Stream SDK
            try:
                from dingtalk_stream import AckMessage
                from dingtalk_stream.client import StreamClient
                from dingtalk_stream.handlers import CallbackHandler
            except ImportError:
                logger.warning("钉钉 Stream SDK 未安装，Stream 模式不可用")
                logger.info("安装方法: pip install dingtalk-stream")
                return
            
            logger.info("Stream 模式监听启动")
            
            # 创建 Stream 客户端
            client = StreamClient(
                client_id=self.app_key,
                client_secret=self.app_secret
            )
            
            # 注册回调处理器
            class MessageHandler(CallbackHandler):
                def __init__(self, adapter):
                    super().__init__()
                    self.adapter = adapter
                
                async def process(self, callback_data):
                    """处理消息"""
                    try:
                        # 解析消息
                        message_data = callback_data.data
                        
                        # 创建消息对象
                        from ..base import AdapterMessage
                        message = AdapterMessage(
                            user_id=message_data.get('senderStaffId', ''),
                            content=message_data.get('text', {}).get('content', ''),
                            platform='dingtalk',
                            channel_id=message_data.get('conversationId'),
                            message_id=message_data.get('msgId'),
                            metadata=message_data
                        )
                        
                        # 处理消息
                        await self.adapter.handle_message(message)
                        
                        # 返回确认
                        return AckMessage.STATUS_OK, "success"
                        
                    except Exception as e:
                        logger.error(f"处理消息失败: {e}", exc_info=True)
                        return AckMessage.STATUS_SYSTEM_EXCEPTION, str(e)
            
            # 注册处理器
            client.register_callback_handler(
                "/v1.0/im/bot/messages/get",
                MessageHandler(self)
            )
            
            # 启动客户端
            await client.start()
            
            # 保持运行
            while self._running:
                await asyncio.sleep(1)
            
            # 停止客户端
            await client.stop()
            
        except Exception as e:
            logger.error(f"Stream 监听失败: {e}", exc_info=True)
    
    async def handle_webhook(self, data: dict):
        """
        处理 Webhook 回调
        
        这个方法应该被 Web 服务器调用
        
        Args:
            data: Webhook 数据
        """
        try:
            # 解析消息
            msg_type = data.get("msgtype")
            
            if msg_type != "text":
                logger.debug(f"忽略非文本消息: {msg_type}")
                return
            
            text = data.get("text", {}).get("content", "")
            sender_id = data.get("senderId")
            sender_nick = data.get("senderNick")
            conversation_id = data.get("conversationId")
            
            # 检查是否 @机器人
            at_users = data.get("atUsers", [])
            if not at_users:
                return
            
            logger.debug(f"收到消息: {sender_nick} - {text[:50]}...")
            
            # 构建适配器消息
            message = AdapterMessage(
                user_id=sender_id,
                content=text,
                platform=self.platform_name,
                channel_id=conversation_id,
                metadata={
                    "sender_nick": sender_nick,
                    "conversation_id": conversation_id,
                    "at_users": at_users
                }
            )
            
            # 处理消息
            response = await self._call_agent(message)
            
            if response:
                # 发送响应，@发送者
                await self.send_message(
                    sender_id,
                    response,
                    at_mobiles=[sender_id]
                )
            
        except Exception as e:
            logger.error(f"处理 Webhook 失败: {e}", exc_info=True)
