"""
AIOS v2 DeepSeek 客户端

实现 DeepSeek API 的 LLM 客户端。
DeepSeek API 兼容 OpenAI 格式。
"""

import logging
from typing import List, Optional, AsyncIterator

try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    AsyncOpenAI = None
    OPENAI_AVAILABLE = False

from .base import BaseLLMClient, Message, CompletionResponse


logger = logging.getLogger(__name__)


class DeepSeekClient(BaseLLMClient):
    """DeepSeek LLM 客户端"""
    
    def __init__(self, api_key: str, model: str = "deepseek-chat", **kwargs):
        """
        初始化 DeepSeek 客户端
        
        Args:
            api_key: DeepSeek API 密钥
            model: 模型名称 (deepseek-chat, deepseek-coder 等)
            **kwargs: 其他配置参数
        """
        super().__init__(api_key, model, **kwargs)
        
        if not OPENAI_AVAILABLE or AsyncOpenAI is None:
            raise ImportError(
                "DeepSeek 客户端需要 openai 包。\n"
                "安装方法: pip install openai"
            )
        
        # DeepSeek 使用 OpenAI 兼容接口
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=kwargs.get("base_url", "https://api.deepseek.com"),
            timeout=kwargs.get("timeout", 60.0)
        )
    
    async def complete(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> CompletionResponse:
        """生成完成响应"""
        try:
            # 转换消息格式
            formatted_messages = [msg.to_dict() for msg in messages]
            
            # 调用 API
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            choice = response.choices[0]
            
            return CompletionResponse(
                content=choice.message.content or "",
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                finish_reason=choice.finish_reason
            )
            
        except Exception as e:
            logger.error(f"DeepSeek API 调用失败: {e}")
            raise
    
    async def stream_complete(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """流式生成完成响应"""
        try:
            # 转换消息格式
            formatted_messages = [msg.to_dict() for msg in messages]
            
            # 调用流式 API
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                **kwargs
            )
            
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"DeepSeek 流式 API 调用失败: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        """
        生成文本嵌入向量
        
        注意: DeepSeek 不提供嵌入 API，此方法抛出异常
        """
        raise NotImplementedError("DeepSeek 不支持嵌入 API，请使用 OpenAI 或其他提供商")
