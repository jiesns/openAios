"""配对安全中间件"""

import logging
from typing import Optional

from .system import PairingSystem
from .templates import MessageTemplates

logger = logging.getLogger(__name__)


class PairingMiddleware:
    """配对安全中间件
    
    集成到适配器的中间件层，处理访问控制。
    """
    
    def __init__(
        self,
        pairing_system: PairingSystem,
        message_templates: Optional[MessageTemplates] = None
    ):
        """初始化中间件
        
        Args:
            pairing_system: 配对系统实例
            message_templates: 消息模板
        """
        self.pairing_system = pairing_system
        self.message_templates = message_templates or MessageTemplates()
    
    async def process_message(
        self,
        user_id: str,
        channel: str,
        message_text: str,
        send_message_callback
    ) -> bool:
        """处理消息，检查访问权限
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            message_text: 消息文本
            send_message_callback: 发送消息的回调函数，签名为 async def(user_id, text)
            
        Returns:
            是否允许消息通过
        """
        # 检查访问权限
        has_access, pairing_code = await self.pairing_system.check_access(
            user_id, channel
        )
        
        if has_access:
            # 允许通过
            return True
        
        # 获取策略
        policy = self.pairing_system.get_policy(channel)
        
        if policy == "closed":
            # Closed 模式：发送访问受限消息
            await self._send_closed_message(user_id, send_message_callback)
            return False
        
        # Pairing 模式：处理配对流程
        if pairing_code:
            # 已有配对请求，发送等待消息
            await self._send_pending_message(
                user_id, pairing_code, send_message_callback
            )
        else:
            # 创建新的配对请求
            code = await self.pairing_system.create_pairing_request(
                user_id=user_id,
                channel=channel,
                metadata={"first_message": message_text}
            )
            await self._send_pairing_request_message(
                user_id, code, send_message_callback
            )
        
        return False
    
    async def _send_pairing_request_message(
        self,
        user_id: str,
        code: str,
        send_message_callback
    ) -> None:
        """发送配对请求消息
        
        Args:
            user_id: 用户 ID
            code: 配对码
            send_message_callback: 发送消息的回调函数
        """
        try:
            message = self.message_templates.get_pairing_request_message(code)
            await send_message_callback(user_id, message)
            logger.info(f"Sent pairing request message to user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to send pairing request message: {e}")
    
    async def _send_pending_message(
        self,
        user_id: str,
        code: str,
        send_message_callback
    ) -> None:
        """发送配对等待消息
        
        Args:
            user_id: 用户 ID
            code: 配对码
            send_message_callback: 发送消息的回调函数
        """
        try:
            message = self.message_templates.get_pairing_pending_message(code)
            await send_message_callback(user_id, message)
            logger.info(f"Sent pairing pending message to user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to send pairing pending message: {e}")
    
    async def _send_closed_message(
        self,
        user_id: str,
        send_message_callback
    ) -> None:
        """发送关闭模式消息
        
        Args:
            user_id: 用户 ID
            send_message_callback: 发送消息的回调函数
        """
        try:
            message = self.message_templates.get_closed_message()
            await send_message_callback(user_id, message)
            logger.info(f"Sent closed mode message to user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to send closed mode message: {e}")
    
    async def send_approval_notification(
        self,
        user_id: str,
        send_message_callback
    ) -> None:
        """发送批准通知
        
        Args:
            user_id: 用户 ID
            send_message_callback: 发送消息的回调函数
        """
        try:
            message = self.message_templates.get_approval_message()
            await send_message_callback(user_id, message)
            logger.info(f"Sent approval notification to user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to send approval notification: {e}")
    
    async def send_rejection_notification(
        self,
        user_id: str,
        send_message_callback
    ) -> None:
        """发送拒绝通知
        
        Args:
            user_id: 用户 ID
            send_message_callback: 发送消息的回调函数
        """
        try:
            message = self.message_templates.get_rejection_message()
            await send_message_callback(user_id, message)
            logger.info(f"Sent rejection notification to user {user_id}")
        except Exception as e:
            logger.warning(f"Failed to send rejection notification: {e}")
