"""
系统原生 TTS 引擎实现

提供基于系统原生 TTS 的语音合成功能（离线可用）。
支持 Windows (SAPI), macOS (NSSpeechSynthesizer), Linux (espeak)。
"""

import asyncio
import logging
import platform
from typing import Optional, List, AsyncIterator
import io

from .base import TTSEngine, SynthesisResult, VoiceInfo

logger = logging.getLogger(__name__)


class NativeTTSEngine(TTSEngine):
    """系统原生 TTS 引擎"""
    
    def __init__(self, default_voice: Optional[str] = None):
        """
        初始化原生 TTS 引擎
        
        Args:
            default_voice: 默认语音（如果为 None，使用系统默认）
        """
        self.default_voice = default_voice
        self._engine = None
        self._system = platform.system()
        
    @property
    def name(self) -> str:
        """引擎名称"""
        return "native"
    
    async def initialize(self) -> None:
        """初始化引擎"""
        try:
            import pyttsx3
            
            # 创建 TTS 引擎
            self._engine = pyttsx3.init()
            
            # 设置默认语音
            if self.default_voice:
                self._engine.setProperty('voice', self.default_voice)
            
            logger.info(f"原生 TTS 引擎初始化成功 (system={self._system})")
            
        except ImportError:
            logger.error("未安装 pyttsx3，请运行: pip install pyttsx3")
            raise
        except Exception as e:
            logger.error(f"原生 TTS 引擎初始化失败: {e}")
            raise
    
    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """
        合成语音
        
        Args:
            text: 要合成的文本
            voice: 语音 ID
            **kwargs: 其他参数
                - rate: 语速（words per minute，默认 200）
                - volume: 音量（0.0-1.0，默认 1.0）
                - output_file: 输出文件路径（可选）
        
        Returns:
            SynthesisResult: 合成结果
        """
        if not self._engine:
            await self.initialize()
        
        try:
            # 设置语音
            if voice:
                self._engine.setProperty('voice', voice)
            
            # 设置参数
            rate = kwargs.get("rate", 200)
            volume = kwargs.get("volume", 1.0)
            
            self._engine.setProperty('rate', rate)
            self._engine.setProperty('volume', volume)
            
            # 生成音频文件
            import tempfile
            output_file = kwargs.get("output_file")
            
            if not output_file:
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                output_file = temp_file.name
                temp_file.close()
            
            # 保存到文件
            self._engine.save_to_file(text, output_file)
            await asyncio.to_thread(self._engine.runAndWait)
            
            # 读取音频数据
            with open(output_file, 'rb') as f:
                audio_data = f.read()
            
            # 如果是临时文件，删除它
            if not kwargs.get("output_file"):
                import os
                os.unlink(output_file)
            
            # 计算时长（近似，基于文本长度和语速）
            # 假设平均每个字 0.3 秒
            duration = len(text) * 0.3
            
            return SynthesisResult(
                audio_data=audio_data,
                sample_rate=22050,  # pyttsx3 默认采样率
                duration=duration,
                voice=voice or self.default_voice or "default",
                engine=self.name,
                metadata={
                    "format": "wav",
                    "system": self._system
                }
            )
            
        except Exception as e:
            logger.error(f"原生 TTS 合成失败: {e}")
            return SynthesisResult(
                audio_data=b"",
                sample_rate=22050,
                duration=0.0,
                voice=voice or self.default_voice or "default",
                engine=self.name,
                error=str(e)
            )
    
    async def synthesize_stream(
        self,
        text: str,
        voice: Optional[str] = None,
        **kwargs
    ) -> AsyncIterator[bytes]:
        """
        流式合成语音
        
        注意：pyttsx3 不支持流式合成，这里模拟流式输出
        """
        if not self._engine:
            await self.initialize()
        
        try:
            # 执行批量合成
            result = await self.synthesize(text, voice, **kwargs)
            
            if result.error:
                yield b""
                return
            
            # 分块返回音频数据
            chunk_size = 4096
            audio_data = result.audio_data
            
            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i + chunk_size]
                yield chunk
                await asyncio.sleep(0.01)  # 模拟流式延迟
                
        except Exception as e:
            logger.error(f"原生 TTS 流式合成失败: {e}")
            yield b""
    
    async def list_voices(
        self,
        language: Optional[str] = None
    ) -> List[VoiceInfo]:
        """
        列出可用的语音
        
        Args:
            language: 语言代码（如 zh）
        
        Returns:
            List[VoiceInfo]: 语音列表
        """
        if not self._engine:
            await self.initialize()
        
        try:
            # 获取语音列表
            voices_data = self._engine.getProperty('voices')
            
            voices = []
            for voice_data in voices_data:
                # 解析语言
                voice_languages = getattr(voice_data, 'languages', [])
                if voice_languages:
                    voice_lang = voice_languages[0] if isinstance(voice_languages[0], str) else "unknown"
                else:
                    voice_lang = "unknown"
                
                # 过滤语言
                if language and not voice_lang.startswith(language):
                    continue
                
                # 解析性别
                gender = "neutral"
                if hasattr(voice_data, 'gender'):
                    gender = voice_data.gender.lower()
                
                voices.append(VoiceInfo(
                    id=voice_data.id,
                    name=voice_data.name,
                    language=voice_lang.split("-")[0] if "-" in voice_lang else voice_lang,
                    gender=gender,
                    locale=voice_lang,
                    sample_rate=22050,
                    metadata={
                        "system": self._system,
                        "age": getattr(voice_data, 'age', None)
                    }
                ))
            
            return voices
            
        except Exception as e:
            logger.error(f"获取原生语音列表失败: {e}")
            return []
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            if self._engine:
                # pyttsx3 会自动清理
                self._engine.stop()
                self._engine = None
                logger.info("原生 TTS 引擎已清理")
        except Exception as e:
            logger.error(f"原生 TTS 引擎清理失败: {e}")
