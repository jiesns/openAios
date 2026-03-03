"""STT 引擎基类"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, AsyncIterator
import logging

logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    """转录结果数据类"""
    
    text: str
    """识别的文本"""
    
    confidence: float
    """置信度 (0-1)"""
    
    language: str
    """识别的语言"""
    
    duration: float
    """音频时长（秒）"""
    
    engine: str
    """使用的引擎"""
    
    timestamp: datetime = field(default_factory=datetime.now)
    """时间戳"""
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    """额外元数据"""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "text": self.text,
            "confidence": self.confidence,
            "language": self.language,
            "duration": self.duration,
            "engine": self.engine,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


class STTEngine(ABC):
    """STT 引擎基类
    
    所有 STT 引擎必须继承此类并实现抽象方法。
    """
    
    def __init__(self, **config):
        """初始化引擎
        
        Args:
            **config: 引擎特定的配置参数
        """
        self.config = config
        self._initialized = False
        logger.info(f"{self.name} 引擎初始化")
    
    @property
    @abstractmethod
    def name(self) -> str:
        """引擎名称"""
        pass
    
    @abstractmethod
    async def initialize(self) -> None:
        """初始化引擎资源"""
        pass
    
    @abstractmethod
    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "auto",
        **kwargs
    ) -> TranscriptionResult:
        """转录音频
        
        Args:
            audio_data: 音频数据（bytes）
            language: 语言代码（如 "zh-CN", "en-US"），"auto" 表示自动检测
            **kwargs: 引擎特定的参数
            
        Returns:
            转录结果
        """
        pass
    
    @abstractmethod
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "auto",
        **kwargs
    ) -> AsyncIterator[str]:
        """流式转录音频
        
        Args:
            audio_stream: 音频数据流
            language: 语言代码
            **kwargs: 引擎特定的参数
            
        Yields:
            转录的文本片段
        """
        pass
    
    async def cleanup(self) -> None:
        """清理引擎资源"""
        logger.info(f"{self.name} 引擎清理资源")
    
    def is_initialized(self) -> bool:
        """检查引擎是否已初始化"""
        return self._initialized
