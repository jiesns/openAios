"""
AIOS v2 智谱 AI 客户端

实现智谱 AI (GLM) API 的 LLM 客户端。
"""

import logging
from typing import List, Optional, AsyncIterator

try:
    from zhipuai import ZhipuAI
    ZHIPUAI_AVAILABLE = True
except ImportError:
    ZhipuAI = None
    ZHIPUAI_AVAILABLE = False

from .base import BaseLLMClient, Message, CompletionResponse, MessageRole


logger = logging.getLogger(__name__)


class ZhipuClient(BaseLLMClient):
    """智谱 AI LLM 客户端"""
    
    def __init__(self, api_key: str, model: str = "glm-4", **kwargs):
        """
        初始化智谱 AI 客户端
        
        Args:
            api_key: 智谱 AI API 密钥
            model: 模型名称 (glm-4, glm-4-flash, glm-3-turbo 等)
            **kwargs: 其他配置参数
        """
        super().__init__(api_key, model, **kwargs)
        
        if not ZHIPUAI_AVAILABLE or ZhipuAI is None:
            raise ImportError(
                "智谱 AI 客户端需要 zhipuai 包。\n"
                "安装方法: pip install zhipuai\n"
                "或安装完整版: pip install aios-v2[zhipu]"
            )
        
        self.client = ZhipuAI(api_key=api_key)
    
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
            
            # 调用 API (智谱 SDK 暂不支持异步，使用同步调用)
            response = self.client.chat.completions.create(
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
            logger.error(f"智谱 AI API 调用失败: {e}")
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
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                **kwargs
            )
            
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error(f"智谱 AI 流式 API 调用失败: {e}")
            raise
    
    async def embed(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        try:
            response = self.client.embeddings.create(
                model=self.config.get("embedding_model", "embedding-2"),
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            logger.error(f"智谱 AI 嵌入 API 调用失败: {e}")
            raise
