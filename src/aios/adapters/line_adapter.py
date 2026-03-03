"""
AIOS v2 Line 适配器

通过 Line Messaging API 集成 AIOS，适用于日本、台湾、泰国等地区。
"""

import asyncio
import logging
from typing import Optional, List, Set, Callable, Any, Dict
from pathlib import Path

from .base import BaseAdapter, AdapterMessage
from .file_transfer import FileTransferMixin, FileMessage, FileType


logger = logging.getLogger(__name__)


class LineAdapter(BaseAdapter, FileTransferMixin):
    """
    Line 适配器
    
    使用 Line Messaging API 实现 Line Bot 集成。
    
    特性:
    - 文本消息
    - 图片、视频、音频消息
    - 位置消息
    - 贴图消息
    - 快速回复（Quick Reply）
    - 富文本消息（Flex Message）
    - 推送消息
    - 群组和聊天室支持
    """
    
    def __init__(
        self,
        channel_access_token: str,
        channel_secret: str,
        agent_callback: Callable[[AdapterMessage], Any],
        webhook_url: Optional[str] = None,
        allowed_users: Optional[List[str]] = None,
        allowed_groups: Optional[List[str]] = None,
        **kwargs
    ):
        """
        初始化 Line 适配器
        
        Args:
            channel_access_token: Line Channel Access Token
            channel_secret: Line Channel Secret
            agent_callback: 代理回调函数
            webhook_url: Webhook URL（可选）
            allowed_users: 允许的用户 ID 列表（可选）
            allowed_groups: 允许的群组 ID 列表（可选）
            **kwargs: 其他配置参数
        """
        super().__init__(agent_callback, **kwargs)
        
        self.channel_access_token = channel_access_token
        self.channel_secret = channel_secret
        self.webhook_url = webhook_url
        self.allowed_users: Set[str] = set(allowed_users or [])
        self.allowed_groups: Set[str] = set(allowed_groups or [])
        
        # Line API 配置
        self.api_base_url = "https://api.line.me/v2/bot"
        
        # Webhook 服务器
        self.webhook_app = None
        self.webhook_task = None
        
        # Line SDK（延迟导入）
        self.line_bot_api = None
        self.handler = None
        
        logger.info(
            f"Line 适配器已初始化: "
            f"allowed_users={len(self.allowed_users)}, "
            f"allowed_groups={len(self.allowed_groups)}"
        )
    
    @property
    def platform_name(self) -> str:
        return "line"
    
    async def start(self) -> None:
        """启动 Line Bot"""
        if self._running:
            logger.warning("Line 适配器已在运行")
            return
        
        try:
            # 导入 Line SDK
            from linebot import LineBotApi, WebhookHandler
            from linebot.exceptions import InvalidSignatureError
            from linebot.models import MessageEvent, TextMessage
            
            logger.info("正在启动 Line Bot...")
            
            # 创建 Line Bot API 实例
            self.line_bot_api = LineBotApi(self.channel_access_token)
            self.handler = WebhookHandler(self.channel_secret)
            
            # 启动 Webhook 服务器
            if self.webhook_url:
                await self._start_webhook_server()
            
            self._running = True
            logger.info("Line Bot 已启动")
            
        except ImportError:
            logger.error(
                "未安装 line-bot-sdk 库。"
                "请运行: pip install line-bot-sdk"
            )
            raise
        except Exception as e:
            logger.error(f"启动 Line Bot 失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止 Line Bot"""
        if not self._running:
            logger.warning("Line 适配器未运行")
            return
        
        try:
            logger.info("正在停止 Line Bot...")
            
            # 停止 Webhook 服务器
            if self.webhook_task:
                self.webhook_task.cancel()
                try:
                    await self.webhook_task
                except asyncio.CancelledError:
                    pass
            
            self._running = False
            logger.info("Line Bot 已停止")
            
        except Exception as e:
            logger.error(f"停止 Line Bot 失败: {e}", exc_info=True)
            raise
    
    async def _start_webhook_server(self):
        """启动 Webhook 服务器"""
        try:
            from fastapi import FastAPI, Request, HTTPException
            from linebot.exceptions import InvalidSignatureError
            import uvicorn
            
            app = FastAPI()
            
            @app.post("/webhook")
            async def webhook(request: Request):
                """处理 Line Webhook"""
                try:
                    # 获取签名
                    signature = request.headers.get('X-Line-Signature', '')
                    
                    # 获取请求体
                    body = await request.body()
                    body_str = body.decode('utf-8')
                    
                    # 验证签名并处理事件
                    try:
                        events = self.handler.parse(body_str, signature)
                    except InvalidSignatureError:
                        logger.error("Invalid signature")
                        raise HTTPException(status_code=400, detail="Invalid signature")
                    
                    # 处理事件
                    for event in events:
                        await self._handle_event(event)
                    
                    return {"status": "ok"}
                    
                except Exception as e:
                    logger.error(f"处理 Webhook 失败: {e}", exc_info=True)
                    raise HTTPException(status_code=500, detail=str(e))
            
            self.webhook_app = app
            
            # 在后台任务中运行服务器
            config = uvicorn.Config(
                app,
                host="0.0.0.0",
                port=8081,
                log_level="info"
            )
            server = uvicorn.Server(config)
            self.webhook_task = asyncio.create_task(server.serve())
            
            logger.info(f"Webhook 服务器已启动: {self.webhook_url}")
            
        except ImportError:
            logger.error("未安装 fastapi 或 uvicorn 库")
            raise
        except Exception as e:
            logger.error(f"启动 Webhook 服务器失败: {e}", exc_info=True)
            raise
    
    async def _handle_event(self, event):
        """处理 Line 事件"""
        from linebot.models import MessageEvent, TextMessage
        
        try:
            # 只处理消息事件
            if not isinstance(event, MessageEvent):
                return
            
            # 检查权限
            if not await self._check_permission(event):
                return
            
            # 获取消息内容
            if isinstance(event.message, TextMessage):
                content = event.message.text
            else:
                content = f"[{event.message.type}消息]"
            
            # 构建适配器消息
            message = AdapterMessage(
                user_id=event.source.user_id,
                content=content,
                platform=self.platform_name,
                channel_id=getattr(event.source, 'group_id', None) or 
                          getattr(event.source, 'room_id', None),
                message_id=event.message.id,
                metadata={
                    "source_type": event.source.type,
                    "timestamp": event.timestamp,
                    "reply_token": event.reply_token
                }
            )
            
            logger.debug(f"收到消息: {message.user_id} - {content[:50]}...")
            
            # 处理消息
            response = await self._call_agent(message)
            
            # 回复消息
            if response:
                await self._reply_message(event.reply_token, response)
            
        except Exception as e:
            logger.error(f"处理事件失败: {e}", exc_info=True)
    
    async def _check_permission(self, event) -> bool:
        """检查权限"""
        # 检查用户
        user_id = event.source.user_id
        if self.allowed_users and user_id not in self.allowed_users:
            logger.warning(f"用户未授权: {user_id}")
            return False
        
        # 检查群组
        if event.source.type in ['group', 'room']:
            group_id = getattr(event.source, 'group_id', None) or \
                      getattr(event.source, 'room_id', None)
            if self.allowed_groups and group_id not in self.allowed_groups:
                logger.warning(f"群组未授权: {group_id}")
                return False
        
        return True
    
    async def _reply_message(self, reply_token: str, content: str):
        """回复消息"""
        from linebot.models import TextSendMessage
        
        try:
            self.line_bot_api.reply_message(
                reply_token,
                TextSendMessage(text=content)
            )
            logger.debug("消息已回复")
        except Exception as e:
            logger.error(f"回复消息失败: {e}", exc_info=True)
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.line_bot_api:
            logger.error("Line Bot 未运行")
            return False
        
        try:
            from linebot.models import TextSendMessage
            
            self.line_bot_api.push_message(
                user_id,
                TextSendMessage(text=content)
            )
            
            logger.debug(f"消息已发送: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}", exc_info=True)
            return False
    
    async def send_image(
        self,
        user_id: str,
        image_path: str,
        caption: Optional[str] = None,
        **kwargs
    ) -> bool:
        """
        发送图片消息
        
        Args:
            user_id: 用户 ID
            image_path: 图片路径
            caption: 图片说明（Line 不支持，会作为单独消息发送）
            **kwargs: 额外参数
            
        Returns:
            是否成功
        """
        if not self._running or not self.line_bot_api:
            logger.error("Line Bot 未运行")
            return False
        
        try:
            from linebot.models import ImageSendMessage, TextSendMessage
            
            # Line 需要图片的 URL
            # 这里需要先上传图片到可访问的 URL
            image_url = kwargs.get('image_url')
            if not image_url:
                logger.error("Line 需要图片 URL，请提供 image_url 参数")
                return False
            
            # 发送图片
            self.line_bot_api.push_message(
                user_id,
                ImageSendMessage(
                    original_content_url=image_url,
                    preview_image_url=image_url
                )
            )
            
            # 如果有说明，单独发送
            if caption:
                self.line_bot_api.push_message(
                    user_id,
                    TextSendMessage(text=caption)
                )
            
            logger.info(f"图片已发送: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"发送图片失败: {e}", exc_info=True)
            return False
    
    async def send_quick_reply(
        self,
        user_id: str,
        content: str,
        quick_reply_items: List[Dict[str, str]]
    ) -> bool:
        """
        发送快速回复消息
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            quick_reply_items: 快速回复选项列表
                [{"label": "选项1", "text": "文本1"}, ...]
            
        Returns:
            是否成功
        """
        if not self._running or not self.line_bot_api:
            logger.error("Line Bot 未运行")
            return False
        
        try:
            from linebot.models import (
                TextSendMessage,
                QuickReply,
                QuickReplyButton,
                MessageAction
            )
            
            # 创建快速回复按钮
            items = []
            for item in quick_reply_items[:13]:  # Line 最多 13 个选项
                items.append(
                    QuickReplyButton(
                        action=MessageAction(
                            label=item['label'],
                            text=item['text']
                        )
                    )
                )
            
            # 发送消息
            self.line_bot_api.push_message(
                user_id,
                TextSendMessage(
                    text=content,
                    quick_reply=QuickReply(items=items)
                )
            )
            
            logger.info(f"快速回复消息已发送: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"发送快速回复失败: {e}", exc_info=True)
            return False
    
    async def send_flex_message(
        self,
        user_id: str,
        alt_text: str,
        flex_content: Dict
    ) -> bool:
        """
        发送 Flex Message（富文本消息）
        
        Args:
            user_id: 用户 ID
            alt_text: 替代文本
            flex_content: Flex Message 内容（JSON）
            
        Returns:
            是否成功
        """
        if not self._running or not self.line_bot_api:
            logger.error("Line Bot 未运行")
            return False
        
        try:
            from linebot.models import FlexSendMessage
            
            self.line_bot_api.push_message(
                user_id,
                FlexSendMessage(
                    alt_text=alt_text,
                    contents=flex_content
                )
            )
            
            logger.info(f"Flex Message 已发送: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"发送 Flex Message 失败: {e}", exc_info=True)
            return False
