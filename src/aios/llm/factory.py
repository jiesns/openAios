"""
AIOS v2 LLM 工厂

提供统一的 LLM 客户端创建接口。
"""

import logging
from typing import Optional
from ..core.config import Config
from .base import BaseLLMClient
from .openai_client import OpenAIClient
from .anthropic_client import AnthropicClient
from .zhipu_client import ZhipuClient
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


logger = logging.getLogger(__name__)


class LLMFactory:
    """LLM 客户端工厂"""
    
    # 支持的提供商
    PROVIDERS = {
        "openai": OpenAIClient,
        "anthropic": AnthropicClient,
        "zhipu": ZhipuClient,
        "deepseek": DeepSeekClient,
        "qwen": QwenClient
    }
    
    # 默认模型
    DEFAULT_MODELS = {
        "openai": "gpt-4",
        "anthropic": "claude-3-5-sonnet-20241022",
        "zhipu": "glm-4",
        "deepseek": "deepseek-chat",
        "qwen": "qwen-turbo"
    }
    
    @classmethod
    def create(
        cls,
        provider: str,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[Config] = None,
        **kwargs
    ) -> BaseLLMClient:
        """
        创建 LLM 客户端
        
        Args:
            provider: 提供商名称 (openai, anthropic, zhipu, deepseek, qwen)
            api_key: API 密钥，如果为 None 则从配置读取
            model: 模型名称，如果为 None 则使用默认模型
            config: 配置对象，用于读取 API 密钥
            **kwargs: 其他配置参数
            
        Returns:
            LLM 客户端实例
            
        Raises:
            ValueError: 如果提供商不支持或缺少 API 密钥
        """
        provider = provider.lower()
        
        if provider not in cls.PROVIDERS:
            raise ValueError(
                f"不支持的 LLM 提供商: {provider}. "
                f"支持的提供商: {', '.join(cls.PROVIDERS.keys())}"
            )
        
        # 获取 API 密钥
        if api_key is None:
            if config is None:
                raise ValueError(f"必须提供 api_key 或 config 参数")
            
            api_key = cls._get_api_key_from_config(provider, config)
            
            if api_key is None:
                raise ValueError(f"配置中缺少 {provider} 的 API 密钥")
        
        # 获取模型名称
        if model is None:
            model = cls.DEFAULT_MODELS[provider]
        
        # 创建客户端
        client_class = cls.PROVIDERS[provider]
        client = client_class(api_key=api_key, model=model, **kwargs)
        
        logger.info(f"创建 LLM 客户端: {provider} ({model})")
        
        return client
    
    @classmethod
    def _get_api_key_from_config(cls, provider: str, config: Config) -> Optional[str]:
        """
        从配置中获取 API 密钥
        
        Args:
            provider: 提供商名称
            config: 配置对象
            
        Returns:
            API 密钥或 None
        """
        key_mapping = {
            "openai": config.api.openai_api_key,
            "anthropic": config.api.anthropic_api_key,
            "zhipu": config.api.zhipu_api_key,
            "deepseek": config.api.deepseek_api_key,
            "qwen": config.api.qwen_api_key
        }
        
        return key_mapping.get(provider)
    
    @classmethod
    def create_from_config(cls, config: Config, provider: Optional[str] = None) -> BaseLLMClient:
        """
        从配置创建 LLM 客户端
        
        如果未指定提供商，则使用配置中第一个可用的 API 密钥。
        
        Args:
            config: 配置对象
            provider: 提供商名称（可选）
            
        Returns:
            LLM 客户端实例
            
        Raises:
            ValueError: 如果没有可用的 API 密钥
        """
        if provider:
            return cls.create(provider=provider, config=config)
        
        # 按优先级尝试各提供商
        priority = ["openai", "anthropic", "zhipu", "deepseek", "qwen"]
        
        for prov in priority:
            api_key = cls._get_api_key_from_config(prov, config)
            if api_key:
                return cls.create(provider=prov, config=config)
        
        raise ValueError("配置中没有可用的 LLM API 密钥")
    
    @classmethod
    def list_providers(cls) -> list:
        """
        列出所有支持的提供商
        
        Returns:
            提供商名称列表
        """
        return list(cls.PROVIDERS.keys())
