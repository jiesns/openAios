"""
Google Cloud Speech STT 引擎实现

提供基于 Google Cloud Speech-to-Text API 的语音识别功能。
"""

import asyncio
import logging
from typing import Optional, Dict, Any, AsyncIterator
from pathlib import Path

from .base import STTEngine, TranscriptionResult

logger = logging.getLogger(__name__)


class GoogleSTTEngine(STTEngine):
    """Google Cloud Speech STT 引擎"""
    
    def __init__(
        self,
        credentials_path: Optional[str] = None,
        project_id: Optional[str] = None,
        model: str = "default",
        use_enhanced: bool = True
    ):
        """
        初始化 Google STT 引擎
        
        Args:
            credentials_path: Google Cloud 凭证文件路径
            project_id: Google Cloud 项目 ID
            model: 识别模型（default, command_and_search, phone_call, video）
            use_enhanced: 是否使用增强模型
        """
        self.credentials_path = credentials_path
        self.project_id = project_id
        self.model = model
        self.use_enhanced = use_enhanced
        self._client = None
        self._streaming_config = None
        
    @property
    def name(self) -> str:
        """引擎名称"""
        return "google"
    
    async def initialize(self) -> None:
        """初始化引擎"""
        try:
            from google.cloud import speech
            import google.auth
            
            # 设置凭证
            if self.credentials_path:
                import os
                os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = self.credentials_path
            
            # 创建客户端
            self._client = speech.SpeechClient()
            
            logger.info(f"Google STT 引擎初始化成功 (model={self.model})")
            
        except ImportError:
            logger.error("未安装 google-cloud-speech，请运行: pip install google-cloud-speech")
            raise
        except Exception as e:
            logger.error(f"Google STT 引擎初始化失败: {e}")
            raise
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "zh-CN",
        **kwargs
    ) -> TranscriptionResult:
        """
        转录音频数据
        
        Args:
            audio_data: 音频数据（字节）
            language: 语言代码（如 zh-CN, en-US）
            **kwargs: 其他参数
                - sample_rate: 采样率（默认 16000）
                - encoding: 音频编码（默认 LINEAR16）
                - enable_automatic_punctuation: 自动标点（默认 True）
                - model: 覆盖默认模型
        
        Returns:
            TranscriptionResult: 转录结果
        """
        if not self._client:
            await self.initialize()
        
        try:
            from google.cloud import speech
            
            # 配置音频
            sample_rate = kwargs.get("sample_rate", 16000)
            encoding = kwargs.get("encoding", "LINEAR16")
            
            # 映射编码
            encoding_map = {
                "LINEAR16": speech.RecognitionConfig.AudioEncoding.LINEAR16,
                "FLAC": speech.RecognitionConfig.AudioEncoding.FLAC,
                "MULAW": speech.RecognitionConfig.AudioEncoding.MULAW,
                "AMR": speech.RecognitionConfig.AudioEncoding.AMR,
                "AMR_WB": speech.RecognitionConfig.AudioEncoding.AMR_WB,
                "OGG_OPUS": speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
                "WEBM_OPUS": speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            }
            
            audio = speech.RecognitionAudio(content=audio_data)
            
            # 配置识别
            model = kwargs.get("model", self.model)
            config = speech.RecognitionConfig(
                encoding=encoding_map.get(encoding, speech.RecognitionConfig.AudioEncoding.LINEAR16),
                sample_rate_hertz=sample_rate,
                language_code=language,
                model=model,
                use_enhanced=self.use_enhanced,
                enable_automatic_punctuation=kwargs.get("enable_automatic_punctuation", True),
            )
            
            # 执行识别
            response = await asyncio.to_thread(
                self._client.recognize,
                config=config,
                audio=audio
            )
            
            # 处理结果
            if not response.results:
                return TranscriptionResult(
                    text="",
                    confidence=0.0,
                    language=language,
                    engine=self.name
                )
            
            # 获取最佳结果
            result = response.results[0]
            alternative = result.alternatives[0]
            
            return TranscriptionResult(
                text=alternative.transcript,
                confidence=alternative.confidence,
                language=language,
                engine=self.name,
                metadata={
                    "model": model,
                    "use_enhanced": self.use_enhanced
                }
            )
            
        except Exception as e:
            logger.error(f"Google STT 转录失败: {e}")
            return TranscriptionResult(
                text="",
                confidence=0.0,
                language=language,
                engine=self.name,
                error=str(e)
            )
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "zh-CN",
        **kwargs
    ) -> AsyncIterator[str]:
        """
        流式转录音频流
        
        Args:
            audio_stream: 音频流（异步迭代器）
            language: 语言代码
            **kwargs: 其他参数
        
        Yields:
            str: 转录的文本片段
        """
        if not self._client:
            await self.initialize()
        
        try:
            from google.cloud import speech
            
            # 配置音频
            sample_rate = kwargs.get("sample_rate", 16000)
            encoding = kwargs.get("encoding", "LINEAR16")
            
            # 映射编码
            encoding_map = {
                "LINEAR16": speech.RecognitionConfig.AudioEncoding.LINEAR16,
                "FLAC": speech.RecognitionConfig.AudioEncoding.FLAC,
                "MULAW": speech.RecognitionConfig.AudioEncoding.MULAW,
                "AMR": speech.RecognitionConfig.AudioEncoding.AMR,
                "AMR_WB": speech.RecognitionConfig.AudioEncoding.AMR_WB,
                "OGG_OPUS": speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
                "WEBM_OPUS": speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            }
            
            # 配置流式识别
            model = kwargs.get("model", self.model)
            config = speech.RecognitionConfig(
                encoding=encoding_map.get(encoding, speech.RecognitionConfig.AudioEncoding.LINEAR16),
                sample_rate_hertz=sample_rate,
                language_code=language,
                model=model,
                use_enhanced=self.use_enhanced,
                enable_automatic_punctuation=kwargs.get("enable_automatic_punctuation", True),
            )
            
            streaming_config = speech.StreamingRecognitionConfig(
                config=config,
                interim_results=kwargs.get("interim_results", True)
            )
            
            # 创建请求生成器
            async def request_generator():
                # 第一个请求包含配置
                yield speech.StreamingRecognizeRequest(streaming_config=streaming_config)
                
                # 后续请求包含音频数据
                async for chunk in audio_stream:
                    yield speech.StreamingRecognizeRequest(audio_content=chunk)
            
            # 执行流式识别
            requests = request_generator()
            
            # 在线程中运行流式识别
            def run_streaming():
                responses = self._client.streaming_recognize(requests)
                return list(responses)
            
            responses = await asyncio.to_thread(run_streaming)
            
            # 处理响应
            for response in responses:
                if not response.results:
                    continue
                
                result = response.results[0]
                if not result.alternatives:
                    continue
                
                # 只返回最终结果
                if result.is_final:
                    yield result.alternatives[0].transcript
            
        except Exception as e:
            logger.error(f"Google STT 流式转录失败: {e}")
            yield f"[错误: {e}]"
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            if self._client:
                # Google Cloud 客户端会自动清理
                self._client = None
                logger.info("Google STT 引擎已清理")
        except Exception as e:
            logger.error(f"Google STT 引擎清理失败: {e}")
