"""
AIOS v2 通义千问客户端

实现阿里云通义千问 API 的 LLM 客户端。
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


class QwenClient(BaseLLMClient):
    """通义千问 LLM 客户端"""
    
    def __init__(self, api_key: str, model: str = "qwen-turbo", **kwargs):
        """
        初始化通义千问客户端
        
        Args:
            api_key: 通义千问 API 密钥
            model: 模型名称 (qwen-turbo, qwen-plus, qwen-max 等)
            **kwargs: 其他配置参数
        """
        super().__init__(api_key, model, **kwargs)
        
        if not OPENAI_AVAILABLE or AsyncOpenAI is None:
            raise ImportError(
                "通义千问客户端需要 openai 包。\n"
                "安装方法: pip install openai"
            )
        
        # 通义千问使用 OpenAI 兼容接口
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=kwargs.get("base_url", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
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
            logger.error(f"通义千问 API 调用失败: {e}")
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
            logger.error(f"通义千问流式 API 调用失败: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        try:
            response = await self.client.embeddings.create(
                model=self.config.get("embedding_model", "text-embedding-v1"),
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            logger.error(f"通义千问嵌入 API 调用失败: {e}")
            raise
