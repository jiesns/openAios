"""STT 管理器"""

import logging
from typing import Dict, List, Optional, AsyncIterator

from .engines.stt import STTEngine, TranscriptionResult

logger = logging.getLogger(__name__)


class STTManager:
    """STT 管理器
    
    管理多个 STT 引擎，提供统一的转录接口。
    """
    
    def __init__(
        self,
        engine: str = "whisper",
        language: str = "auto",
        fallback_engines: Optional[List[str]] = None
    ):
        """初始化 STT 管理器
        
        Args:
            engine: 默认引擎名称
            language: 默认语言
            fallback_engines: 降级引擎列表
        """
        self.default_engine = engine
        self.default_language = language
        self.fallback_engines = fallback_engines or []
        
        self._engines: Dict[str, STTEngine] = {}
        self._initialized = False
        
        logger.info(
            f"STT 管理器初始化: engine={engine}, language={language}"
        )
    
    def register_engine(self, name: str, engine: STTEngine) -> None:
        """注册 STT 引擎
        
        Args:
            name: 引擎名称
            engine: 引擎实例
        """
        self._engines[name] = engine
        logger.info(f"注册 STT 引擎: {name}")
    
    async def initialize(self) -> None:
        """初始化所有引擎"""
        if self._initialized:
            return
        
        for name, engine in self._engines.items():
            try:
                await engine.initialize()
                logger.info(f"STT 引擎 {name} 初始化成功")
            except Exception as e:
                logger.error(f"STT 引擎 {name} 初始化失败: {e}")
        
        self._initialized = True
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: Optional[str] = None,
        engine: Optional[str] = None,
        **kwargs
    ) -> TranscriptionResult:
        """转录音频
        
        Args:
            audio_data: 音频数据
            language: 语言代码（None 使用默认）
            engine: 引擎名称（None 使用默认）
            **kwargs: 引擎特定参数
            
        Returns:
            转录结果
        """
        if not self._initialized:
            await self.initialize()
        
        lang = language or self.default_language
        eng = engine or self.default_engine
        
        # 尝试使用指定引擎
        if eng in self._engines:
            try:
                result = await self._engines[eng].transcribe(
                    audio_data, lang, **kwargs
                )
                logger.info(f"使用 {eng} 引擎转录成功")
                return result
            except Exception as e:
                logger.error(f"{eng} 引擎转录失败: {e}")
        
        # 尝试降级引擎
        for fallback in self.fallback_engines:
            if fallback in self._engines:
                try:
                    logger.info(f"尝试降级引擎: {fallback}")
                    result = await self._engines[fallback].transcribe(
                        audio_data, lang, **kwargs
                    )
                    logger.info(f"降级引擎 {fallback} 转录成功")
                    return result
                except Exception as e:
                    logger.error(f"降级引擎 {fallback} 失败: {e}")
        
        raise RuntimeError("所有 STT 引擎都失败了")
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        engine: Optional[str] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """流式转录
        
        Args:
            audio_stream: 音频数据流
            language: 语言代码
            engine: 引擎名称
            **kwargs: 引擎特定参数
            
        Yields:
            转录的文本片段
        """
        if not self._initialized:
            await self.initialize()
        
        lang = language or self.default_language
        eng = engine or self.default_engine
        
        if eng not in self._engines:
            raise ValueError(f"未知的引擎: {eng}")
        
        async for text in self._engines[eng].transcribe_stream(
            audio_stream, lang, **kwargs
        ):
            yield text
    
    def list_engines(self) -> List[str]:
        """列出所有已注册的引擎"""
        return list(self._engines.keys())
    
    async def cleanup(self) -> None:
        """清理所有引擎"""
        for name, engine in self._engines.items():
            try:
                await engine.cleanup()
                logger.info(f"清理引擎: {name}")
            except Exception as e:
                logger.error(f"清理引擎 {name} 失败: {e}")
