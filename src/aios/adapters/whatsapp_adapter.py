"""
AIOS v2 WhatsApp 适配器

通过 WhatsApp Business API 集成 AIOS。
"""

import asyncio
import logging
from typing import Optional, List, Set, Callable, Any, Dict
from pathlib import Path

from .base import BaseAdapter, AdapterMessage
from .file_transfer import FileTransferMixin, FileMessage, FileType


logger = logging.getLogger(__name__)


class WhatsAppAdapter(BaseAdapter, FileTransferMixin):
    """
    WhatsApp 适配器
    
    使用 WhatsApp Business API 实现 WhatsApp 集成。
    
    特性:
    - 文本消息
    - 媒体消息（图片、文档、音频、视频）
    - 模板消息
    - 交互式消息（按钮、列表）
    - Webhook 接收消息
    - 消息状态追踪
    """
    
    def __init__(
        self,
        phone_number_id: str,
        access_token: str,
        verify_token: str,
        agent_callback: Callable[[AdapterMessage], Any],
        webhook_url: Optional[str] = None,
        allowed_numbers: Optional[List[str]] = None,
        **kwargs
    ):
        """
        初始化 WhatsApp 适配器
        
        Args:
            phone_number_id: WhatsApp Business 电话号码 ID
            access_token: Facebook Graph API 访问令牌
            verify_token: Webhook 验证令牌
            agent_callback: 代理回调函数
            webhook_url: Webhook URL（可选）
            allowed_numbers: 允许的电话号码列表（可选）
            **kwargs: 其他配置参数
        """
        super().__init__(agent_callback, **kwargs)
        
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self.verify_token = verify_token
        self.webhook_url = webhook_url
        self.allowed_numbers: Set[str] = set(allowed_numbers or [])
        
        # API 配置
        self.api_version = kwargs.get('api_version', 'v18.0')
        self.api_base_url = f"https://graph.facebook.com/{self.api_version}"
        
        # Webhook 服务器
        self.webhook_app = None
        self.webhook_task = None
        
        logger.info(
            f"WhatsApp 适配器已初始化: "
            f"phone_number_id={phone_number_id}, "
            f"allowed_numbers={len(self.allowed_numbers)}"
        )
    
    @property
    def platform_name(self) -> str:
        return "whatsapp"
    
    async def start(self) -> None:
        """启动 WhatsApp 适配器"""
        if self._running:
            logger.warning("WhatsApp 适配器已在运行")
            return
        
        try:
            logger.info("正在启动 WhatsApp 适配器...")
            
            # 启动 Webhook 服务器
            if self.webhook_url:
                await self._start_webhook_server()
            
            self._running = True
            logger.info("WhatsApp 适配器已启动")
            
        except Exception as e:
            logger.error(f"启动 WhatsApp 适配器失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止 WhatsApp 适配器"""
        if not self._running:
            logger.warning("WhatsApp 适配器未运行")
            return
        
        try:
            logger.info("正在停止 WhatsApp 适配器...")
            
            # 停止 Webhook 服务器
            if self.webhook_task:
                self.webhook_task.cancel()
                try:
                    await self.webhook_task
                except asyncio.CancelledError:
                    pass
            
            self._running = False
            logger.info("WhatsApp 适配器已停止")
            
        except Exception as e:
            logger.error(f"停止 WhatsApp 适配器失败: {e}", exc_info=True)
            raise
    
    async def _start_webhook_server(self):
        """启动 Webhook 服务器"""
        try:
            from fastapi import FastAPI, Request, Response
            import uvicorn
            
            app = FastAPI()
            
            @app.get("/webhook")
            async def verify_webhook(request: Request):
                """验证 Webhook"""
                mode = request.query_params.get("hub.mode")
                token = request.query_params.get("hub.verify_token")
                challenge = request.query_params.get("hub.challenge")
                
                if mode == "subscribe" and token == self.verify_token:
                    logger.info("Webhook 验证成功")
                    return Response(content=challenge, media_type="text/plain")
                else:
                    logger.warning("Webhook 验证失败")
                    return Response(status_code=403)
            
            @app.post("/webhook")
            async def receive_webhook(request: Request):
                """接收 Webhook 消息"""
                try:
                    data = await request.json()
                    await self._handle_webhook(data)
                    return {"status": "ok"}
                except Exception as e:
                    logger.error(f"处理 Webhook 失败: {e}", exc_info=True)
                    return {"status": "error", "message": str(e)}
            
            self.webhook_app = app
            
            # 在后台任务中运行服务器
            config = uvicorn.Config(
                app,
                host="0.0.0.0",
                port=8080,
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
    
    async def _handle_webhook(self, data: Dict[str, Any]):
        """处理 Webhook 数据"""
        try:
            # 解析 WhatsApp 消息
            entry = data.get("entry", [])[0]
            changes = entry.get("changes", [])[0]
            value = changes.get("value", {})
            
            # 获取消息
            messages = value.get("messages", [])
            if not messages:
                return
            
            for message_data in messages:
                await self._process_message(message_data)
                
        except Exception as e:
            logger.error(f"处理 Webhook 数据失败: {e}", exc_info=True)
    
    async def _process_message(self, message_data: Dict[str, Any]):
        """处理单条消息"""
        try:
            from_number = message_data.get("from")
            message_id = message_data.get("id")
            timestamp = message_data.get("timestamp")
            message_type = message_data.get("type")
            
            # 检查权限
            if self.allowed_numbers and from_number not in self.allowed_numbers:
                logger.warning(f"电话号码未授权: {from_number}")
                return
            
            # 提取消息内容
            content = ""
            if message_type == "text":
                content = message_data.get("text", {}).get("body", "")
            elif message_type == "image":
                content = "[图片消息]"
            elif message_type == "document":
                content = "[文档消息]"
            elif message_type == "audio":
                content = "[语音消息]"
            elif message_type == "video":
                content = "[视频消息]"
            else:
                content = f"[{message_type}消息]"
            
            logger.debug(f"收到消息: {from_number} - {content[:50]}...")
            
            # 构建适配器消息
            message = AdapterMessage(
                user_id=from_number,
                content=content,
                platform=self.platform_name,
                message_id=message_id,
                metadata={
                    "timestamp": timestamp,
                    "type": message_type,
                    "raw_data": message_data
                }
            )
            
            # 处理消息
            await self.handle_message(message)
            
        except Exception as e:
            logger.error(f"处理消息失败: {e}", exc_info=True)
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息到 WhatsApp
        
        Args:
            user_id: 电话号码
            content: 消息内容
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running:
            logger.error("WhatsApp 适配器未运行")
            return False
        
        try:
            import aiohttp
            
            url = f"{self.api_base_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "messaging_product": "whatsapp",
                "to": user_id,
                "type": "text",
                "text": {
                    "body": content
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        logger.error(f"发送消息失败: HTTP {resp.status} - {error_text}")
                        return False
                    
                    result = await resp.json()
                    logger.debug(f"消息已发送: {result}")
                    return True
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}", exc_info=True)
            return False
    
    async def send_template_message(
        self,
        user_id: str,
        template_name: str,
        language_code: str = "en",
        components: Optional[List[Dict]] = None
    ) -> bool:
        """
        发送模板消息
        
        Args:
            user_id: 电话号码
            template_name: 模板名称
            language_code: 语言代码
            components: 模板组件
            
        Returns:
            是否发送成功
        """
        try:
            import aiohttp
            
            url = f"{self.api_base_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "messaging_product": "whatsapp",
                "to": user_id,
                "type": "template",
                "template": {
                    "name": template_name,
                    "language": {
                        "code": language_code
                    }
                }
            }
            
            if components:
                data["template"]["components"] = components
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        logger.error(f"发送模板消息失败: HTTP {resp.status} - {error_text}")
                        return False
                    
                    result = await resp.json()
                    logger.debug(f"模板消息已发送: {result}")
                    return True
            
        except Exception as e:
            logger.error(f"发送模板消息失败: {e}", exc_info=True)
            return False
    
    # ========================================================================
    # 文件传输功能
    # ========================================================================
    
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
            user_id: 电话号码
            image_path: 图片路径
            caption: 图片说明
            **kwargs: 额外参数
            
        Returns:
            是否成功
        """
        try:
            # 先上传图片
            media_id = await self._upload_media(image_path, "image")
            
            if not media_id:
                return False
            
            # 发送图片消息
            import aiohttp
            
            url = f"{self.api_base_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "messaging_product": "whatsapp",
                "to": user_id,
                "type": "image",
                "image": {
                    "id": media_id
                }
            }
            
            if caption:
                data["image"]["caption"] = caption
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        logger.error(f"发送图片失败: HTTP {resp.status} - {error_text}")
                        return False
                    
                    logger.info(f"图片已发送: {user_id}")
                    return True
            
        except Exception as e:
            logger.error(f"发送图片失败: {e}", exc_info=True)
            return False
    
    async def send_document(
        self,
        user_id: str,
        document_path: str,
        caption: Optional[str] = None,
        **kwargs
    ) -> bool:
        """
        发送文档消息
        
        Args:
            user_id: 电话号码
            document_path: 文档路径
            caption: 文档说明
            **kwargs: 额外参数
            
        Returns:
            是否成功
        """
        try:
            # 先上传文档
            media_id = await self._upload_media(document_path, "document")
            
            if not media_id:
                return False
            
            # 发送文档消息
            import aiohttp
            
            url = f"{self.api_base_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            data = {
                "messaging_product": "whatsapp",
                "to": user_id,
                "type": "document",
                "document": {
                    "id": media_id,
                    "filename": Path(document_path).name
                }
            }
            
            if caption:
                data["document"]["caption"] = caption
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        logger.error(f"发送文档失败: HTTP {resp.status} - {error_text}")
                        return False
                    
                    logger.info(f"文档已发送: {user_id}")
                    return True
            
        except Exception as e:
            logger.error(f"发送文档失败: {e}", exc_info=True)
            return False
    
    async def _upload_media(self, file_path: str, media_type: str) -> Optional[str]:
        """
        上传媒体文件
        
        Args:
            file_path: 文件路径
            media_type: 媒体类型（image, document, audio, video）
            
        Returns:
            媒体 ID，失败返回 None
        """
        try:
            import aiohttp
            
            url = f"{self.api_base_url}/{self.phone_number_id}/media"
            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }
            
            # 准备文件数据
            with open(file_path, "rb") as f:
                file_data = f.read()
            
            form_data = aiohttp.FormData()
            form_data.add_field(
                "file",
                file_data,
                filename=Path(file_path).name,
                content_type=self._get_content_type(file_path)
            )
            form_data.add_field("messaging_product", "whatsapp")
            form_data.add_field("type", media_type)
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, data=form_data) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        logger.error(f"上传媒体失败: HTTP {resp.status} - {error_text}")
                        return None
                    
                    result = await resp.json()
                    media_id = result.get("id")
                    logger.info(f"媒体已上传: {media_id}")
                    return media_id
            
        except Exception as e:
            logger.error(f"上传媒体失败: {e}", exc_info=True)
            return None
    
    def _get_content_type(self, file_path: str) -> str:
        """获取文件的 Content-Type"""
        import mimetypes
        content_type, _ = mimetypes.guess_type(file_path)
        return content_type or "application/octet-stream"
