"""
AIOS v2 Anthropic 客户端

实现 Anthropic Claude API 的 LLM 客户端。
"""

import logging
from typing import List, Optional, AsyncIterator
try:
    from anthropic import AsyncAnthropic
except ImportError:
    AsyncAnthropic = None

from .base import BaseLLMClient, Message, CompletionResponse, MessageRole


logger = logging.getLogger(__name__)


class AnthropicClient(BaseLLMClient):
    """Anthropic Claude LLM 客户端"""
    
    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022", **kwargs):
        """
        初始化 Anthropic 客户端
        
        Args:
            api_key: Anthropic API 密钥
            model: 模型名称
            **kwargs: 其他配置参数
        """
        super().__init__(api_key, model, **kwargs)
        
        if AsyncAnthropic is None:
            raise ImportError("请安装 anthropic 包: pip install anthropic")
        
        self.client = AsyncAnthropic(
            api_key=api_key,
            timeout=kwargs.get("timeout", 60.0)
        )
    
    def _convert_messages(self, messages: List[Message]) -> tuple:
        """
        转换消息格式为 Anthropic 格式
        
        Returns:
            (system_message, messages)
        """
        system_message = None
        converted_messages = []
        
        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_message = msg.content
            else:
                converted_messages.append({
                    "role": "user" if msg.role == MessageRole.USER else "assistant",
                    "content": msg.content
                })
        
        return system_message, converted_messages
    
    async def complete(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> CompletionResponse:
        """生成完成响应"""
        try:
            system_message, converted_messages = self._convert_messages(messages)
            
            # 调用 API
            response = await self.client.messages.create(
                model=self.model,
                messages=converted_messages,
                system=system_message,
                temperature=temperature,
                max_tokens=max_tokens or 4096,
                **kwargs
            )
            
            return CompletionResponse(
                content=response.content[0].text if response.content else "",
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                },
                finish_reason=response.stop_reason
            )
            
        except Exception as e:
            logger.error(f"Anthropic API 调用失败: {e}")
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
            system_message, converted_messages = self._convert_messages(messages)
            
            # 调用流式 API
            async with self.client.messages.stream(
                model=self.model,
                messages=converted_messages,
                system=system_message,
                temperature=temperature,
                max_tokens=max_tokens or 4096,
                **kwargs
            ) as stream:
                async for text in stream.text_stream:
                    yield text
                    
        except Exception as e:
            logger.error(f"Anthropic 流式 API 调用失败: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        """
        生成文本嵌入向量
        
        注意: Anthropic 不提供嵌入 API，此方法抛出异常
        """
        raise NotImplementedError("Anthropic 不支持嵌入 API，请使用 OpenAI 或其他提供商")
