"""
AIOS v2 飞书适配器

通过飞书机器人 API 集成 AIOS，适用于企业协作。
"""

import asyncio
import logging
import hmac
import hashlib
import base64
import json
from typing import Optional, List, Set, Callable, Any

from .base import BaseAdapter, AdapterMessage


logger = logging.getLogger(__name__)


class FeishuAdapter(BaseAdapter):
    """
    飞书适配器
    
    使用飞书机器人 Webhook 和事件订阅集成。
    
    特性:
    - 群聊机器人
    - Webhook 消息
    - 事件订阅
    - 富文本消息
    - 卡片消息
    - @提及
    - 斜杠命令
    """
    
    def __init__(
        self,
        webhook_url: str,
        secret: str,
        agent_callback: Callable[[AdapterMessage], Any],
        app_id: Optional[str] = None,
        app_secret: Optional[str] = None,
        verification_token: Optional[str] = None,
        allowed_groups: Optional[List[str]] = None,
        **kwargs
    ):
        """
        初始化飞书适配器
        
        Args:
            webhook_url: Webhook URL
            secret: 签名密钥
            agent_callback: 代理回调函数
            app_id: 应用 ID（事件订阅）
            app_secret: 应用 Secret（事件订阅）
            verification_token: 验证 Token
            allowed_groups: 允许的群组 ID 列表
            **kwargs: 其他配置参数
        """
        super().__init__(agent_callback, **kwargs)
        
        self.webhook_url = webhook_url
        self.secret = secret
        self.app_id = app_id
        self.app_secret = app_secret
        self.verification_token = verification_token
        self.allowed_groups: Set[str] = set(allowed_groups or [])
        
        # HTTP 客户端（延迟初始化）
        self.session = None
        self._access_token = None
        self._token_expires_at = 0
        
        logger.info(
            f"飞书适配器已初始化: "
            f"allowed_groups={len(self.allowed_groups)}"
        )
    
    @property
    def platform_name(self) -> str:
        return "feishu"
    
    async def start(self) -> None:
        """启动飞书 Bot"""
        if self._running:
            logger.warning("飞书适配器已在运行")
            return
        
        try:
            import aiohttp
            
            logger.info("正在启动飞书 Bot...")
            
            # 创建 HTTP 会话
            self.session = aiohttp.ClientSession()
            
            # 如果配置了应用凭证，获取 access_token
            if self.app_id and self.app_secret:
                await self._refresh_access_token()
            
            self._running = True
            logger.info("飞书 Bot 已启动")
            
        except ImportError:
            logger.error(
                "未安装 aiohttp 库。"
                "请运行: pip install aiohttp"
            )
            raise
        except Exception as e:
            logger.error(f"启动飞书 Bot 失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止飞书 Bot"""
        if not self._running:
            logger.warning("飞书适配器未运行")
            return
        
        try:
            logger.info("正在停止飞书 Bot...")
            
            if self.session:
                await self.session.close()
            
            self._running = False
            logger.info("飞书 Bot 已停止")
            
        except Exception as e:
            logger.error(f"停止飞书 Bot 失败: {e}", exc_info=True)
            raise
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息（通过 Webhook）
        
        Args:
            user_id: 用户 ID（对于 Webhook，此参数被忽略）
            content: 消息内容
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.session:
            logger.error("飞书 Bot 未运行")
            return False
        
        try:
            # 生成签名
            timestamp, sign = self._generate_sign()
            
            # 构建消息体
            data = {
                "timestamp": timestamp,
                "sign": sign,
                "msg_type": "text",
                "content": {
                    "text": content
                }
            }
            
            # 发送消息
            async with self.session.post(self.webhook_url, json=data) as response:
                result = await response.json()
                
                if result.get("code") == 0:
                    logger.debug("消息已发送")
                    return True
                else:
                    logger.error(f"发送消息失败: {result}")
                    return False
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}", exc_info=True)
            return False
    
    async def send_rich_text(
        self,
        title: str,
        content: List[List[dict]],
        **kwargs
    ) -> bool:
        """
        发送富文本消息
        
        Args:
            title: 标题
            content: 富文本内容（二维数组）
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.session:
            logger.error("飞书 Bot 未运行")
            return False
        
        try:
            # 生成签名
            timestamp, sign = self._generate_sign()
            
            # 构建消息体
            data = {
                "timestamp": timestamp,
                "sign": sign,
                "msg_type": "post",
                "content": {
                    "post": {
                        "zh_cn": {
                            "title": title,
                            "content": content
                        }
                    }
                }
            }
            
            # 发送消息
            async with self.session.post(self.webhook_url, json=data) as response:
                result = await response.json()
                
                if result.get("code") == 0:
                    logger.debug("富文本消息已发送")
                    return True
                else:
                    logger.error(f"发送富文本消息失败: {result}")
                    return False
            
        except Exception as e:
            logger.error(f"发送富文本消息失败: {e}", exc_info=True)
            return False
    
    async def send_card(
        self,
        card_content: dict,
        **kwargs
    ) -> bool:
        """
        发送卡片消息
        
        Args:
            card_content: 卡片内容
            **kwargs: 额外参数
            
        Returns:
            是否发送成功
        """
        if not self._running or not self.session:
            logger.error("飞书 Bot 未运行")
            return False
        
        try:
            # 生成签名
            timestamp, sign = self._generate_sign()
            
            # 构建消息体
            data = {
                "timestamp": timestamp,
                "sign": sign,
                "msg_type": "interactive",
                "card": card_content
            }
            
            # 发送消息
            async with self.session.post(self.webhook_url, json=data) as response:
                result = await response.json()
                
                if result.get("code") == 0:
                    logger.debug("卡片消息已发送")
                    return True
                else:
                    logger.error(f"发送卡片消息失败: {result}")
                    return False
            
        except Exception as e:
            logger.error(f"发送卡片消息失败: {e}", exc_info=True)
            return False
    
    def _generate_sign(self) -> tuple[str, str]:
        """
        生成签名
        
        Returns:
            (timestamp, sign) 元组
        """
        import time
        
        timestamp = str(int(time.time()))
        string_to_sign = f"{timestamp}\n{self.secret}"
        hmac_code = hmac.new(
            string_to_sign.encode("utf-8"),
            digestmod=hashlib.sha256
        ).digest()
        sign = base64.b64encode(hmac_code).decode('utf-8')
        
        return timestamp, sign
    
    async def _refresh_access_token(self):
        """刷新 access_token"""
        try:
            url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
            
            data = {
                "app_id": self.app_id,
                "app_secret": self.app_secret
            }
            
            async with self.session.post(url, json=data) as response:
                result = await response.json()
                
                if result.get("code") == 0:
                    self._access_token = result["tenant_access_token"]
                    self._token_expires_at = result["expire"]
                    logger.info("access_token 已刷新")
                else:
                    logger.error(f"刷新 access_token 失败: {result}")
            
        except Exception as e:
            logger.error(f"刷新 access_token 失败: {e}", exc_info=True)
    
    async def handle_event(self, data: dict) -> dict:
        """
        处理事件回调
        
        这个方法应该被 Web 服务器调用
        
        Args:
            data: 事件数据
            
        Returns:
            响应数据
        """
        try:
            # URL 验证
            if data.get("type") == "url_verification":
                return {
                    "challenge": data.get("challenge")
                }
            
            # 事件回调
            event = data.get("event", {})
            event_type = data.get("type")
            
            if event_type == "event_callback":
                # 处理消息事件
                if event.get("type") == "message":
                    await self._handle_message_event(event)
            
            return {"code": 0}
            
        except Exception as e:
            logger.error(f"处理事件失败: {e}", exc_info=True)
            return {"code": -1, "msg": str(e)}
    
    async def _handle_message_event(self, event: dict):
        """处理消息事件"""
        try:
            message = event.get("message", {})
            msg_type = message.get("message_type")
            
            if msg_type != "text":
                logger.debug(f"忽略非文本消息: {msg_type}")
                return
            
            content = json.loads(message.get("content", "{}"))
            text = content.get("text", "")
            
            sender = event.get("sender", {})
            sender_id = sender.get("sender_id", {}).get("user_id")
            
            chat_id = message.get("chat_id")
            
            logger.debug(f"收到消息: {sender_id} - {text[:50]}...")
            
            # 构建适配器消息
            adapter_message = AdapterMessage(
                user_id=sender_id,
                content=text,
                platform=self.platform_name,
                channel_id=chat_id,
                metadata={
                    "chat_id": chat_id,
                    "message_id": message.get("message_id"),
                    "chat_type": message.get("chat_type")
                }
            )
            
            # 处理消息
            response = await self._call_agent(adapter_message)
            
            if response:
                # 发送响应
                await self.send_message(sender_id, response)
            
        except Exception as e:
            logger.error(f"处理消息事件失败: {e}", exc_info=True)
