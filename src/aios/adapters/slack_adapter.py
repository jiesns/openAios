"""
AIOS v2 Slack 适配器

通过 Slack Bot API 集成 AIOS，适用于企业用户。
"""

import asyncio
import logging
from typing import Optional, List, Set, Callable, Any
from pathlib import Path

from .base import BaseAdapter, AdapterMessage
from .file_transfer import FileTransferMixin, FileMessage, FileType


logger = logging.getLogger(__name__)


class SlackAdapter(BaseAdapter, FileTransferMixin):
    """
    Slack 适配器
    
    使用 slack-sdk 库实现 Slack Bot 集成。
    
    特性:
    - 工作区和频道支持
    - 斜杠命令
    - 交互式消息
    - 权限控制（工作区、频道）
    - 文件上传/下载
    - 线程回复
    """
    
    def __init__(
        self,
        bot_token: str,
        app_token: str,
        agent_callback: Callable[[AdapterMessage], Any],
        allowed_workspaces: Optional[List[str]] = None,
        allowed_channels: Optional[List[str]] = None,
        **kwargs
    ):
        """
        初始化 Slack 适配器
        
        Args:
            bot_token: Slack Bot Token (xoxb-...)
            app_token: Slack App Token (xapp-...)
            agent_callback: 代理回调函数
            allowed_workspaces: 允许的工作区 ID 列表
            allowed_channels: 允许的频道 ID 列表
            **kwargs: 其他配置参数
        """
        super().__init__(agent_callback, **kwargs)
        
        self.bot_token = bot_token
        self.app_token = app_token
        self.allowed_workspaces: Set[str] = set(allowed_workspaces or [])
        self.allowed_channels: Set[str] = set(allowed_channels or [])
        
        # Slack 客户端（延迟初始化）
        self.app = None
        self.client = None
        self._handler_task = None
        
        logger.info(
            f"Slack 适配器已初始化: "
            f"allowed_workspaces={len(self.allowed_workspaces)}, "
            f"allowed_channels={len(self.allowed_channels)}"
        )
    
    @property
    def platform_name(self) -> str:
        return "slack"
    
    async def start(self) -> None:
        """启动 Slack Bot"""
        if self._running:
            logger.warning("Slack 适配器已在运行")
            return
        
        try:
            # 导入 slack_sdk 库
            from slack_bolt.async_app import AsyncApp
            from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
            
            logger.info("正在启动 Slack Bot...")
            
            # 创建 App
            self.app = AsyncApp(token=self.bot_token)
            self.client = self.app.client
            
            # 注册事件处理器
            self._setup_handlers()
            
            # 创建 Socket Mode Handler
            handler = AsyncSocketModeHandler(self.app, self.app_token)
            
            # 启动 Handler（在后台任务中）
            self._handler_task = asyncio.create_task(handler.start_async())
            
            # 等待连接建立
            await asyncio.sleep(2)
            
            self._running = True
            
            # 获取 Bot 信息
            auth_response = await self.client.auth_test()
            logger.info(f"Slack Bot 已启动: {auth_response['user']}")
            
        except ImportError:
            logger.error(
                "未安装 slack-bolt 库。"
                "请运行: pip install slack-bolt"
            )
            raise
        except Exception as e:
            logger.error(f"启动 Slack Bot 失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止 Slack Bot"""
        if not self._running:
            logger.warning("Slack 适配器未运行")
            return
        
        try:
            logger.info("正在停止 Slack Bot...")
            
            if self._handler_task:
                self._handler_task.cancel()
                try:
                    await self._handler_task
                except asyncio.CancelledError:
                    pass
            
            self._running = False
            logger.info("Slack Bot 已停止")
            
        except Exception as e:
            logger.error(f"停止 Slack Bot 失败: {e}", exc_info=True)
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
            user_id: 用户 ID
            content: 消息内容
            **kwargs: 额外参数（如 channel, thread_ts）
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.client:
            logger.error("Slack Bot 未运行")
            return False
        
        try:
            # 获取频道 ID
            channel = kwargs.pop("channel_id", user_id)
            
            # 发送消息
            await self.client.chat_postMessage(
                channel=channel,
                text=content,
                **kwargs
            )
            
            logger.debug(f"消息已发送: {channel}")
            return True
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}", exc_info=True)
            return False
    
    def _setup_handlers(self):
        """设置事件处理器"""
        
        @self.app.event("app_mention")
        async def handle_mention(event, say):
            """处理 @提及"""
            await self._handle_message_event(event, say)
        
        @self.app.event("message")
        async def handle_message(event, say):
            """处理消息"""
            # 忽略 Bot 自己的消息
            if event.get("bot_id"):
                return
            
            # 只处理直接消息或 @提及
            if event.get("channel_type") == "im":
                await self._handle_message_event(event, say)
        
        @self.app.command("/aios")
        async def handle_command(ack, command, say):
            """处理斜杠命令"""
            await ack()
            await self._handle_slash_command(command, say)
        
        @self.app.command("/aios-help")
        async def handle_help(ack, say):
            """处理帮助命令"""
            await ack()
            help_text = """
📖 *AIOS 帮助*

可用命令：
• `/aios <消息>` - 与 AI 对话
• `/aios-help` - 显示此帮助
• `@AIOS <消息>` - 在频道中与 AI 对话

使用方法：
• 在私聊中直接发送消息
• 在频道中 @AIOS 发送消息
• 使用斜杠命令

需要更多帮助？访问：https://aios.ai/docs
"""
            await say(help_text)
    
    async def _check_permission(self, event: dict) -> bool:
        """
        检查权限
        
        Args:
            event: Slack 事件对象
            
        Returns:
            是否有权限
        """
        # 检查工作区
        team_id = event.get("team")
        if self.allowed_workspaces and team_id not in self.allowed_workspaces:
            logger.warning(f"工作区未授权: {team_id}")
            return False
        
        # 检查频道
        channel_id = event.get("channel")
        if self.allowed_channels and channel_id not in self.allowed_channels:
            logger.warning(f"频道未授权: {channel_id}")
            return False
        
        return True
    
    async def _handle_message_event(self, event: dict, say):
        """处理消息事件"""
        try:
            # 检查权限
            if not await self._check_permission(event):
                await say("抱歉，您没有权限使用此服务。")
                return
            
            user_id = event.get("user")
            channel_id = event.get("channel")
            text = event.get("text", "")
            
            # 移除 @提及
            text = text.replace(f"<@{event.get('bot_id', '')}>", "").strip()
            
            logger.debug(f"收到消息: {user_id} - {text[:50]}...")
            
            # 构建适配器消息
            message = AdapterMessage(
                user_id=user_id,
                content=text,
                platform=self.platform_name,
                channel_id=channel_id,
                metadata={
                    "team": event.get("team"),
                    "channel_type": event.get("channel_type"),
                    "thread_ts": event.get("thread_ts"),
                    "ts": event.get("ts")
                }
            )
            
            # 处理消息
            response = await self._call_agent(message)
            
            if response:
                # 在线程中回复
                await say(
                    text=response,
                    thread_ts=event.get("thread_ts") or event.get("ts")
                )
            
        except Exception as e:
            logger.error(f"处理消息失败: {e}", exc_info=True)
            
            try:
                await say("抱歉，处理您的消息时出错了。请稍后再试。")
            except Exception:
                pass
    
    async def _handle_slash_command(self, command: dict, say):
        """处理斜杠命令"""
        try:
            user_id = command.get("user_id")
            channel_id = command.get("channel_id")
            text = command.get("text", "")
            
            logger.debug(f"收到命令: {user_id} - {text[:50]}...")
            
            # 构建适配器消息
            message = AdapterMessage(
                user_id=user_id,
                content=text,
                platform=self.platform_name,
                channel_id=channel_id,
                metadata={
                    "team_id": command.get("team_id"),
                    "command": command.get("command")
                }
            )
            
            # 处理消息
            response = await self._call_agent(message)
            
            if response:
                await say(response)
            
        except Exception as e:
            logger.error(f"处理命令失败: {e}", exc_info=True)
            await say("抱歉，处理您的命令时出错了。")

    
    # ========================================================================
    # 文件传输功能
    # ========================================================================
    
    async def upload_file(
        self,
        file_path: str,
        file_type: Optional[FileType] = None
    ) -> str:
        """
        上传文件到 Slack
        
        Args:
            file_path: 文件路径
            file_type: 文件类型（可选）
            
        Returns:
            文件 ID
        """
        if not self._running or not self.client:
            logger.error("Slack Bot 未运行")
            raise RuntimeError("Slack Bot 未运行")
        
        try:
            # 上传文件
            response = await self.client.files_upload_v2(
                file=file_path,
                filename=Path(file_path).name
            )
            
            if not response.get("ok"):
                error = response.get("error", "Unknown error")
                logger.error(f"文件上传失败: {error}")
                raise RuntimeError(f"文件上传失败: {error}")
            
            # 获取文件 ID
            file_id = response["file"]["id"]
            logger.info(f"文件上传成功: {file_id}")
            
            return file_id
            
        except Exception as e:
            logger.error(f"上传文件失败: {e}", exc_info=True)
            raise
    
    async def download_file(
        self,
        file_id: str,
        save_path: str
    ) -> bool:
        """
        从 Slack 下载文件
        
        Args:
            file_id: 文件 ID
            save_path: 保存路径
            
        Returns:
            是否成功
        """
        if not self._running or not self.client:
            logger.error("Slack Bot 未运行")
            return False
        
        try:
            # 获取文件信息
            response = await self.client.files_info(file=file_id)
            
            if not response.get("ok"):
                logger.error(f"获取文件信息失败: {response.get('error')}")
                return False
            
            file_info = response["file"]
            url_private = file_info.get("url_private")
            
            if not url_private:
                logger.error("文件没有下载 URL")
                return False
            
            # 下载文件
            import aiohttp
            
            headers = {"Authorization": f"Bearer {self.bot_token}"}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url_private, headers=headers) as resp:
                    if resp.status != 200:
                        logger.error(f"下载文件失败: HTTP {resp.status}")
                        return False
                    
                    # 保存文件
                    with open(save_path, "wb") as f:
                        f.write(await resp.read())
            
            logger.info(f"文件下载成功: {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"下载文件失败: {e}", exc_info=True)
            return False
    
    async def _send_file_with_id(
        self,
        user_id: str,
        file_id: str,
        file_message: FileMessage,
        **kwargs
    ) -> bool:
        """
        使用文件 ID 发送消息
        
        Args:
            user_id: 用户 ID
            file_id: 文件 ID
            file_message: 文件消息
            **kwargs: 额外参数（channel, thread_ts等）
            
        Returns:
            是否成功
        """
        if not self._running or not self.client:
            logger.error("Slack Bot 未运行")
            return False
        
        try:
            # 获取频道 ID
            channel = kwargs.get("channel_id", user_id)
            thread_ts = kwargs.get("thread_ts")
            
            # 分享文件到频道
            response = await self.client.files_sharedPublicURL(file=file_id)
            
            if not response.get("ok"):
                logger.warning(f"设置文件公开失败: {response.get('error')}")
            
            # 发送消息（包含文件）
            message_kwargs = {
                "channel": channel,
                "text": file_message.caption or f"文件: {file_message.file_name}"
            }
            
            if thread_ts:
                message_kwargs["thread_ts"] = thread_ts
            
            # 使用 files.upload 的新版本，直接发送到频道
            response = await self.client.files_upload_v2(
                file=file_message.file_path,
                filename=file_message.file_name,
                initial_comment=file_message.caption,
                channel=channel,
                thread_ts=thread_ts
            )
            
            if not response.get("ok"):
                logger.error(f"发送文件消息失败: {response.get('error')}")
                return False
            
            logger.info(f"文件消息已发送: {channel}")
            return True
            
        except Exception as e:
            logger.error(f"发送文件消息失败: {e}", exc_info=True)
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
            caption: 图片说明
            **kwargs: 额外参数
            
        Returns:
            是否成功
        """
        try:
            file_msg = FileMessage.from_path(image_path, caption=caption)
            
            if file_msg.file_type != FileType.IMAGE:
                logger.error(f"不是图片文件: {image_path}")
                return False
            
            return await self.send_file_message(user_id, file_msg, **kwargs)
            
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
            user_id: 用户 ID
            document_path: 文档路径
            caption: 文档说明
            **kwargs: 额外参数
            
        Returns:
            是否成功
        """
        try:
            file_msg = FileMessage.from_path(document_path, caption=caption)
            
            if file_msg.file_type != FileType.DOCUMENT:
                logger.error(f"不是文档文件: {document_path}")
                return False
            
            return await self.send_file_message(user_id, file_msg, **kwargs)
            
        except Exception as e:
            logger.error(f"发送文档失败: {e}", exc_info=True)
            return False
