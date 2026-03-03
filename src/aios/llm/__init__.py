"""
AIOS v2 LLM 模块

提供统一的 LLM 接口和多提供商支持。
"""

from .base import BaseLLMClient, Message, MessageRole, CompletionResponse
from .factory import LLMFactory

# 延迟导入客户端以避免依赖问题
__all__ = [
    "BaseLLMClient",
    "Message",
    "MessageRole",
    "CompletionResponse",
    "LLMFactory",
]


def __getattr__(name):
    """延迟导入客户端类"""
    if name == "OpenAIClient":
        from .openai_client import OpenAIClient
        return OpenAIClient
    elif name == "AnthropicClient":
        from .anthropic_client import AnthropicClient
        return AnthropicClient
    elif name == "ZhipuClient":
        from .zhipu_client import ZhipuClient
        return ZhipuClient
    elif name == "DeepSeekClient":
        from .deepseek_client import DeepSeekClient
        return DeepSeekClient
    elif name == "QwenClient":
        from .qwen_client import QwenClient
        return QwenClient
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
