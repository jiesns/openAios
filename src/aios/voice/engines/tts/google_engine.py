"""
Google Cloud Text-to-Speech 引擎实现

提供基于 Google Cloud TTS API 的语音合成功能。
"""

import asyncio
import logging
from typing import Optional, List, AsyncIterator

from .base import TTSEngine, SynthesisResult, VoiceInfo

logger = logging.getLogger(__name__)


class GoogleTTSEngine(TTSEngine):
    """Google Cloud TTS 引擎"""
    
    def __init__(
        self,
        credentials_path: Optional[str] = None,
        default_voice: str = "zh-CN-Standard-A"
    ):
        """
        初始化 Google TTS 引擎
        
        Args:
            credentials_path: Google Cloud 凭证文件路径
            default_voice: 默认语音
        """
        self.credentials_path = credentials_path
        self.default_voice = default_voice
        self._client = None
        
    @property
    def name(self) -> str:
        """引擎名称"""
        return "google"
    
    async def initialize(self) -> None:
        """初始化引擎"""
        try:
            from google.cloud import texttospeech
            
            # 设置凭证
            if self.credentials_path:
                import os
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = self.credentials_path
            
            # 创建客户端
            self._client = texttospeech.TextToSpeechClient()
            
            logger.info("Google TTS 引擎初始化成功")
            
        except ImportError:
            logger.error("未安装 google-cloud-texttospeech，请运行: pip install google-cloud-texttospeech")
            raise
        except Exception as e:
            logger.error(f"Google TTS 引擎初始化失败: {e}")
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
            voice: 语音名称（如 zh-CN-Standard-A）
            **kwargs: 其他参数
                - rate: 语速（0.25-4.0，默认 1.0）
                - pitch: 音调（-20.0 到 +20.0，默认 0.0）
                - volume: 音量增益（-96.0 到 +16.0 dB，默认 0.0）
                - sample_rate: 采样率（默认 24000）
                - audio_encoding: 音频编码（MP3, LINEAR16, OGG_OPUS）
        
        Returns:
            SynthesisResult: 合成结果
        """
        if not self._client:
            await self.initialize()
        
        try:
            from google.cloud import texttospeech
            
            voice_name = voice or self.default_voice
            
            # 解析语音名称获取语言代码
            language_code = "-".join(voice_name.split("-")[:2])
            
            # 设置文本输入
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # 设置语音参数
            voice_params = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=voice_name
            )
            
            # 设置音频配置
            sample_rate = kwargs.get("sample_rate", 24000)
            audio_encoding = kwargs.get("audio_encoding", "MP3")
            
            # 映射音频编码
            encoding_map = {
                "MP3": texttospeech.AudioEncoding.MP3,
                "LINEAR16": texttospeech.AudioEncoding.LINEAR16,
                "OGG_OPUS": texttospeech.AudioEncoding.OGG_OPUS,
            }
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=encoding_map.get(audio_encoding, texttospeech.AudioEncoding.MP3),
                sample_rate_hertz=sample_rate,
                speaking_rate=kwargs.get("rate", 1.0),
                pitch=kwargs.get("pitch", 0.0),
                volume_gain_db=kwargs.get("volume", 0.0)
            )
            
            # 执行合成
            response = await asyncio.to_thread(
                self._client.synthesize_speech,
                input=synthesis_input,
                voice=voice_params,
                audio_config=audio_config
            )
            
            # 计算时长（近似）
            # MP3 24kHz: ~3KB/s
            duration = len(response.audio_content) / 3000.0
            
            return SynthesisResult(
                audio_data=response.audio_content,
                sample_rate=sample_rate,
                duration=duration,
                voice=voice_name,
                engine=self.name,
                metadata={
                    "format": audio_encoding.lower(),
                    "language_code": language_code
                }
            )
            
        except Exception as e:
            logger.error(f"Google TTS 合成失败: {e}")
            return SynthesisResult(
                audio_data=b"",
                sample_rate=24000,
                duration=0.0,
                voice=voice or self.default_voice,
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
        
        注意：Google Cloud TTS 不直接支持流式合成，这里模拟流式输出
        """
        if not self._client:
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
            logger.error(f"Google TTS 流式合成失败: {e}")
            yield b""
    
    async def list_voices(
        self,
        language: Optional[str] = None
    ) -> List[VoiceInfo]:
        """
        列出可用的语音
        
        Args:
            language: 语言代码（如 zh-CN）
        
        Returns:
            List[VoiceInfo]: 语音列表
        """
        if not self._client:
            await self.initialize()
        
        try:
            # 获取语音列表
            response = await asyncio.to_thread(
                self._client.list_voices,
                language_code=language
            )
            
            voices = []
            for voice in response.voices:
                # 获取第一个语言代码
                language_code = voice.language_codes[0] if voice.language_codes else "unknown"
                
                # 解析性别
                gender_map = {
                    1: "male",
                    2: "female",
                    0: "neutral"
                }
                gender = gender_map.get(voice.ssml_gender, "neutral")
                
                voices.append(VoiceInfo(
                    id=voice.name,
                    name=voice.name,
                    language=language_code.split("-")[0],
                    gender=gender,
                    locale=language_code,
                    sample_rate=24000,
                    metadata={
                        "natural_sample_rate": voice.natural_sample_rate_hertz,
                        "language_codes": voice.language_codes
                    }
                ))
            
            return voices
            
        except Exception as e:
            logger.error(f"获取 Google 语音列表失败: {e}")
            return []
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            if self._client:
                # Google Cloud 客户端会自动清理
                self._client = None
                logger.info("Google TTS 引擎已清理")
        except Exception as e:
            logger.error(f"Google TTS 引擎清理失败: {e}")
