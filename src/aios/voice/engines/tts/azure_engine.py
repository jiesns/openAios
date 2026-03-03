"""
Azure Speech TTS 引擎实现

提供基于 Azure Cognitive Services Speech 的语音合成功能。
"""

import asyncio
import logging
from typing import Optional, List, AsyncIterator
import io

from .base import TTSEngine, SynthesisResult, VoiceInfo

logger = logging.getLogger(__name__)


class AzureTTSEngine(TTSEngine):
    """Azure Speech TTS 引擎"""
    
    def __init__(
        self,
        speech_key: str,
        speech_region: str,
        default_voice: str = "zh-CN-XiaoxiaoNeural"
    ):
        """
        初始化 Azure TTS 引擎
        
        Args:
            speech_key: Azure Speech 服务密钥
            speech_region: Azure 区域（如 eastus）
            default_voice: 默认语音
        """
        self.speech_key = speech_key
        self.speech_region = speech_region
        self.default_voice = default_voice
        self._speech_config = None
        self._synthesizer = None
        
    @property
    def name(self) -> str:
        """引擎名称"""
        return "azure"
    
    async def initialize(self) -> None:
        """初始化引擎"""
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            # 创建语音配置
            self._speech_config = speechsdk.SpeechConfig(
                subscription=self.speech_key,
                region=self.speech_region
            )
            
            # 设置输出格式
            self._speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Audio24Khz48KBitRateMonoMp3
            )
            
            # 创建合成器（使用内存流）
            audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=False)
            self._synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self._speech_config,
                audio_config=audio_config
            )
            
            logger.info(f"Azure TTS 引擎初始化成功 (region={self.speech_region})")
            
        except ImportError:
            logger.error("未安装 azure-cognitiveservices-speech，请运行: pip install azure-cognitiveservices-speech")
            raise
        except Exception as e:
            logger.error(f"Azure TTS 引擎初始化失败: {e}")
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
            voice: 语音名称（如 zh-CN-XiaoxiaoNeural）
            **kwargs: 其他参数
                - rate: 语速（0.5-2.0，默认 1.0）
                - pitch: 音调（-50 到 +50，默认 0）
                - volume: 音量（0-100，默认 100）
                - style: 语音风格（如 cheerful, sad）
        
        Returns:
            SynthesisResult: 合成结果
        """
        if not self._synthesizer:
            await self.initialize()
        
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            voice_name = voice or self.default_voice
            
            # 构建 SSML
            ssml = self._build_ssml(text, voice_name, **kwargs)
            
            # 执行合成
            result = await asyncio.to_thread(
                self._synthesizer.speak_ssml,
                ssml
            )
            
            # 检查结果
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                audio_data = result.audio_data
                
                # 计算时长（近似）
                # MP3 24kHz 48kbps: ~6KB/s
                duration = len(audio_data) / 6000.0
                
                return SynthesisResult(
                    audio_data=audio_data,
                    sample_rate=24000,
                    duration=duration,
                    voice=voice_name,
                    engine=self.name,
                    metadata={
                        "format": "mp3",
                        "bitrate": "48kbps"
                    }
                )
            else:
                error_msg = f"合成失败: {result.reason}"
                if result.reason == speechsdk.ResultReason.Canceled:
                    cancellation = result.cancellation_details
                    error_msg = f"合成取消: {cancellation.reason} - {cancellation.error_details}"
                
                logger.error(error_msg)
                return SynthesisResult(
                    audio_data=b"",
                    sample_rate=24000,
                    duration=0.0,
                    voice=voice_name,
                    engine=self.name,
                    error=error_msg
                )
                
        except Exception as e:
            logger.error(f"Azure TTS 合成失败: {e}")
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
        
        注意：Azure SDK 不直接支持流式合成，这里模拟流式输出
        """
        if not self._synthesizer:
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
            logger.error(f"Azure TTS 流式合成失败: {e}")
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
        if not self._synthesizer:
            await self.initialize()
        
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            # 获取语音列表
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self._speech_config,
                audio_config=None
            )
            
            result = await asyncio.to_thread(
                synthesizer.get_voices_async().get
            )
            
            voices = []
            for voice in result.voices:
                # 过滤语言
                if language and not voice.locale.startswith(language):
                    continue
                
                voices.append(VoiceInfo(
                    id=voice.short_name,
                    name=voice.local_name,
                    language=voice.locale.split('-')[0],
                    gender=voice.gender.name.lower(),
                    locale=voice.locale,
                    sample_rate=24000,
                    metadata={
                        "voice_type": voice.voice_type.name,
                        "style_list": voice.style_list if hasattr(voice, 'style_list') else []
                    }
                ))
            
            return voices
            
        except Exception as e:
            logger.error(f"获取 Azure 语音列表失败: {e}")
            return []
    
    def _build_ssml(
        self,
        text: str,
        voice: str,
        **kwargs
    ) -> str:
        """
        构建 SSML
        
        Args:
            text: 文本
            voice: 语音名称
            **kwargs: 参数
        
        Returns:
            str: SSML 字符串
        """
        rate = kwargs.get("rate", 1.0)
        pitch = kwargs.get("pitch", 0)
        volume = kwargs.get("volume", 100)
        style = kwargs.get("style")
        
        # 转换语速（1.0 = +0%）
        rate_str = f"{int((rate - 1.0) * 100):+d}%"
        
        # 转换音调
        pitch_str = f"{int(pitch):+d}Hz" if pitch != 0 else "+0Hz"
        
        # 构建 SSML
        ssml = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
        ssml += f'xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="zh-CN">'
        ssml += f'<voice name="{voice}">'
        
        # 添加风格（如果支持）
        if style:
            ssml += f'<mstts:express-as style="{style}">'
        
        # 添加韵律
        ssml += f'<prosody rate="{rate_str}" pitch="{pitch_str}" volume="{volume}">'
        ssml += text
        ssml += '</prosody>'
        
        if style:
            ssml += '</mstts:express-as>'
        
        ssml += '</voice></speak>'
        
        return ssml
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            if self._synthesizer:
                # Azure SDK 会自动清理
                self._synthesizer = None
                self._speech_config = None
                logger.info("Azure TTS 引擎已清理")
        except Exception as e:
            logger.error(f"Azure TTS 引擎清理失败: {e}")
