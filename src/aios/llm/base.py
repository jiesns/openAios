"""
AIOS v2 LLM 基类

定义 LLM 客户端的抽象基类和通用接口。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncIterator
from dataclasses import dataclass
from enum import Enum


class MessageRole(Enum):
    """消息角色"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    FUNCTION = "function"


@dataclass
class Message:
    """消息数据类"""
    role: MessageRole
    content: str
    name: Optional[str] = None
    function_call: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            "role": self.role.value,
            "content": self.content
        }
        if self.name:
            result["name"] = self.name
        if self.function_call:
            result["function_call"] = self.function_call
        return result


@dataclass
class CompletionResponse:
    """完成响应数据类"""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str
    function_call: Optional[Dict[str, Any]] = None


class BaseLLMClient(ABC):
    """
    LLM 客户端抽象基类
    
    定义所有 LLM 客户端必须实现的接口。
    """
    
    def __init__(self, api_key: str, model: str, **kwargs):
        """
        初始化 LLM 客户端
        
        Args:
            api_key: API 密钥
            model: 模型名称
            **kwargs: 其他配置参数
        """
        self.api_key = api_key
        self.model = model
        self.config = kwargs
    
    @abstractmethod
    async def complete(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> CompletionResponse:
        """
        生成完成响应
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数
            
        Returns:
            完成响应
        """
        pass
    
    @abstractmethod
    async def stream_complete(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        流式生成完成响应
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数
            
        Yields:
            响应内容片段
        """
        pass
    
    @abstractmethod
    async def embed(self, text: str) -> List[float]:
        """
        生成文本嵌入向量
        
        Args:
            text: 输入文本
            
        Returns:
            嵌入向量
        """
        pass
    
    def get_model_name(self) -> str:
        """获取模型名称"""
        return self.model
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.model})"
