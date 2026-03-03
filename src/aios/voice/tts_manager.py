"""
TTS 管理器

管理多个 TTS 引擎，提供统一的语音合成接口。
"""

import asyncio
import logging
from typing import Optional, Dict, List, AsyncIterator

from .engines.tts import TTSEngine, SynthesisResult, VoiceInfo

logger = logging.getLogger(__name__)


class TTSManager:
    """TTS 管理器"""
    
    def __init__(
        self,
        engine: str = "native",
        voice: Optional[str] = None
    ):
        """
        初始化 TTS 管理器
        
        Args:
            engine: 默认引擎名称
            voice: 默认语音
        """
        self.default_engine = engine
        self.default_voice = voice
        self.current_engine = engine
        self._engines: Dict[str, TTSEngine] = {}
        self._initialized = False
        
    def register_engine(self, name: str, engine: TTSEngine) -> None:
        """
        注册 TTS 引擎
        
        Args:
            name: 引擎名称
            engine: 引擎实例
        """
        self._engines[name] = engine
        logger.info(f"注册 TTS 引擎: {name}")
    
    def list_engines(self) -> List[str]:
        """
        列出已注册的引擎
        
        Returns:
            List[str]: 引擎名称列表
        """
        return list(self._engines.keys())
    
    def switch_engine(self, engine: str) -> None:
        """
        切换当前引擎
        
        Args:
            engine: 引擎名称
        
        Raises:
            ValueError: 引擎不存在
        """
        if engine not in self._engines:
            raise ValueError(f"引擎不存在: {engine}")
        
        self.current_engine = engine
        logger.info(f"切换到 TTS 引擎: {engine}")
    
    async def initialize(self) -> None:
        """初始化所有引擎"""
        if self._initialized:
            return
        
        for name, engine in self._engines.items():
            try:
                await engine.initialize()
                logger.info(f"TTS 引擎 {name} 初始化成功")
            except Exception as e:
                logger.error(f"TTS 引擎 {name} 初始化失败: {e}")
        
        self._initialized = True
    
    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        engine: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """
        合成语音
        
        Args:
            text: 要合成的文本
            voice: 语音（如果为 None，使用默认语音）
            engine: 引擎名称（如果为 None，使用当前引擎）
            **kwargs: 其他参数
        
        Returns:
            SynthesisResult: 合成结果
        """
        if not self._initialized:
            await self.initialize()
        
        # 选择引擎
        engine_name = engine or self.current_engine
        
        if engine_name not in self._engines:
            logger.error(f"引擎不存在: {engine_name}")
            return SynthesisResult(
                audio_data=b"",
                sample_rate=24000,
                duration=0.0,
                voice=voice or self.default_voice or "default",
                engine=engine_name,
                error=f"引擎不存在: {engine_name}"
            )
        
        # 执行合成
        tts_engine = self._engines[engine_name]
        voice_name = voice or self.default_voice
        
        try:
            result = await tts_engine.synthesize(text, voice_name, **kwargs)
            return result
        except Exception as e:
            logger.error(f"TTS 合成失败 (engine={engine_name}): {e}")
            
            # 尝试降级到其他引擎
            for fallback_name, fallback_engine in self._engines.items():
                if fallback_name == engine_name:
                    continue
                
                try:
                    logger.info(f"尝试降级到引擎: {fallback_name}")
                    result = await fallback_engine.synthesize(text, voice_name, **kwargs)
                    return result
                except Exception as fallback_error:
                    logger.error(f"降级引擎 {fallback_name} 也失败: {fallback_error}")
            
            # 所有引擎都失败
            return SynthesisResult(
                audio_data=b"",
                sample_rate=24000,
                duration=0.0,
                voice=voice_name or "default",
                engine=engine_name,
                error=str(e)
            )
    
    async def synthesize_stream(
        self,
        text: str,
        voice: Optional[str] = None,
        engine: Optional[str] = None,
        **kwargs
    ) -> AsyncIterator[bytes]:
        """
        流式合成语音
        
        Args:
            text: 要合成的文本
            voice: 语音
            engine: 引擎名称
            **kwargs: 其他参数
        
        Yields:
            bytes: 音频数据块
        """
        if not self._initialized:
            await self.initialize()
        
        # 选择引擎
        engine_name = engine or self.current_engine
        
        if engine_name not in self._engines:
            logger.error(f"引擎不存在: {engine_name}")
            yield b""
            return
        
        # 执行流式合成
        tts_engine = self._engines[engine_name]
        voice_name = voice or self.default_voice
        
        try:
            async for chunk in tts_engine.synthesize_stream(text, voice_name, **kwargs):
                yield chunk
        except Exception as e:
            logger.error(f"TTS 流式合成失败 (engine={engine_name}): {e}")
            yield b""
    
    async def list_voices(
        self,
        language: Optional[str] = None,
        engine: Optional[str] = None
    ) -> List[VoiceInfo]:
        """
        列出可用的语音
        
        Args:
            language: 语言代码
            engine: 引擎名称（如果为 None，使用当前引擎）
        
        Returns:
            List[VoiceInfo]: 语音列表
        """
        if not self._initialized:
            await self.initialize()
        
        # 选择引擎
        engine_name = engine or self.current_engine
        
        if engine_name not in self._engines:
            logger.error(f"引擎不存在: {engine_name}")
            return []
        
        # 获取语音列表
        tts_engine = self._engines[engine_name]
        
        try:
            voices = await tts_engine.list_voices(language)
            return voices
        except Exception as e:
            logger.error(f"获取语音列表失败 (engine={engine_name}): {e}")
            return []
    
    async def play(
        self,
        audio_data: bytes,
        sample_rate: int = 24000
    ) -> None:
        """
        播放音频
        
        Args:
            audio_data: 音频数据
            sample_rate: 采样率
        """
        try:
            from .utils import AudioManager
            
            audio_manager = AudioManager(sample_rate=sample_rate)
            await audio_manager.play_stream(audio_data)
            
        except Exception as e:
            logger.error(f"播放音频失败: {e}")
    
    async def speak(
        self,
        text: str,
        voice: Optional[str] = None,
        engine: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        合成并播放语音
        
        Args:
            text: 要合成的文本
            voice: 语音
            engine: 引擎名称
            **kwargs: 其他参数
        """
        # 合成
        result = await self.synthesize(text, voice, engine, **kwargs)
        
        if result.error:
            logger.error(f"合成失败: {result.error}")
            return
        
        # 播放
        await self.play(result.audio_data, result.sample_rate)
    
    async def cleanup(self) -> None:
        """清理所有引擎"""
        for name, engine in self._engines.items():
            try:
                await engine.cleanup()
                logger.info(f"TTS 引擎 {name} 已清理")
            except Exception as e:
                logger.error(f"TTS 引擎 {name} 清理失败: {e}")
        
        self._initialized = False
