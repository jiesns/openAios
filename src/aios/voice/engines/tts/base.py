"""
TTS 引擎基类

定义所有 TTS 引擎必须实现的接口。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, AsyncIterator


@dataclass
class VoiceInfo:
    """语音信息"""
    id: str
    name: str
    language: str
    gender: str  # male, female, neutral
    locale: str  # zh-CN, en-US, etc.
    sample_rate: int = 24000
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class SynthesisResult:
    """语音合成结果"""
    audio_data: bytes
    sample_rate: int
    duration: float  # 秒
    voice: str
    engine: str
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TTSEngine(ABC):
    """TTS 引擎抽象基类"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """引擎名称"""
        pass
    
    @abstractmethod
    async def initialize(self) -> None:
        """
        初始化引擎
        
        Raises:
            Exception: 初始化失败
        """
        pass
    
    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """
        合成语音（批量）
        
        Args:
            text: 要合成的文本
            voice: 语音 ID（如果为 None，使用默认语音）
            **kwargs: 其他参数
                - rate: 语速（0.5-2.0，默认 1.0）
                - pitch: 音调（0.5-2.0，默认 1.0）
                - volume: 音量（0.0-1.0，默认 1.0）
                - sample_rate: 采样率（默认 24000）
        
        Returns:
            SynthesisResult: 合成结果
        """
        pass
    
    @abstractmethod
    async def synthesize_stream(
        self,
        text: str,
        voice: Optional[str] = None,
        **kwargs
    ) -> AsyncIterator[bytes]:
        """
        流式合成语音
        
        Args:
            text: 要合成的文本
            voice: 语音 ID
            **kwargs: 其他参数
        
        Yields:
            bytes: 音频数据块
        """
        pass
    
    @abstractmethod
    async def list_voices(
        self,
        language: Optional[str] = None
    ) -> List[VoiceInfo]:
        """
        列出可用的语音
        
        Args:
            language: 语言代码（如 zh-CN），如果为 None 则返回所有语音
        
        Returns:
            List[VoiceInfo]: 语音列表
        """
        pass
    
    @abstractmethod
    async def cleanup(self) -> None:
        """
        清理资源
        
        释放引擎占用的资源。
        """
        pass
