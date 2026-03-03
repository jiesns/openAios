"""
基础适配器接口

定义所有适配器必须实现的接口。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Callable, Awaitable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AdapterMessage:
    """适配器消息"""
    user_id: str                          # 用户 ID
    content: str                          # 消息内容
    platform: str                         # 平台名称
    channel_id: Optional[str] = None      # 频道/群组 ID
    message_id: Optional[str] = None      # 消息 ID
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'content': self.content,
            'platform': self.platform,
            'channel_id': self.channel_id,
            'message_id': self.message_id,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }


class BaseAdapter(ABC):
    """基础适配器接口"""
    
    def __init__(self, agent_callback: Callable[[str, str, str], Awaitable[str]], **kwargs):
        """
        初始化适配器
        
        Args:
            agent_callback: 代理回调函数 (user_id, content, platform) -> response
            **kwargs: 额外的配置参数
        """
        self.agent_callback = agent_callback
        self._running = False
        self.config = kwargs  # 存储额外的配置参数
    
    @abstractmethod
    async def start(self) -> None:
        """启动适配器"""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """停止适配器"""
        pass
    
    @abstractmethod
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
        pass
    
    async def handle_message(self, message: AdapterMessage) -> None:
        """
        处理接收到的消息
        
        Args:
            message: 适配器消息
        """
        try:
            # 调用代理
            response = await self.agent_callback(
                message.user_id,
                message.content,
                message.platform
            )
            
            # 发送响应
            await self.send_message(message.user_id, response)
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"处理消息失败: {e}", exc_info=True)
            
            # 发送错误消息
            await self.send_message(
                message.user_id,
                "抱歉，处理您的消息时出错了。"
            )
    
    @property
    @abstractmethod
    def platform_name(self) -> str:
        """平台名称"""
        pass
    
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._running
