"""Azure Speech STT 引擎"""

import asyncio
import logging
from typing import AsyncIterator, Optional
import tempfile
from pathlib import Path

from .base import STTEngine, TranscriptionResult

logger = logging.getLogger(__name__)


class AzureSTTEngine(STTEngine):
    """Azure Speech Services STT 引擎
    
    使用 Azure 认知服务进行语音识别。
    """
    
    def __init__(
        self,
        subscription_key: str,
        region: str,
        **config
    ):
        """初始化 Azure STT 引擎
        
        Args:
            subscription_key: Azure 订阅密钥
            region: Azure 区域（如 "eastus"）
            **config: 其他配置
        """
        super().__init__(**config)
        self.subscription_key = subscription_key
        self.region = region
        self._speech_config = None
    
    @property
    def name(self) -> str:
        return "azure"
    
    async def initialize(self) -> None:
        """初始化 Azure Speech SDK"""
        if self._initialized:
            return
        
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            self._speech_config = speechsdk.SpeechConfig(
                subscription=self.subscription_key,
                region=self.region
            )
            
            self._initialized = True
            logger.info(f"Azure STT 引擎初始化完成: region={self.region}")
            
        except ImportError:
            logger.error(
                "Azure Speech SDK 未安装。请安装: "
                "pip install azure-cognitiveservices-speech"
            )
            raise
        except Exception as e:
            logger.error(f"Azure STT 初始化失败: {e}")
            raise
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "auto",
        **kwargs
    ) -> TranscriptionResult:
        """转录音频
        
        Args:
            audio_data: 音频数据
            language: 语言代码（如 "zh-CN", "en-US"）
            **kwargs: 其他参数
            
        Returns:
            转录结果
        """
        if not self._initialized:
            await self.initialize()
        
        import azure.cognitiveservices.speech as speechsdk
        
        # 设置语言
        if language != "auto":
            self._speech_config.speech_recognition_language = language
        
        # 将音频数据写入临时文件
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_data)
            temp_path = f.name
        
        try:
            # 创建音频配置
            audio_config = speechsdk.AudioConfig(filename=temp_path)
            
            # 创建识别器
            recognizer = speechsdk.SpeechRecognizer(
                speech_config=self._speech_config,
                audio_config=audio_config
            )
            
            # 执行识别
            result = await asyncio.to_thread(recognizer.recognize_once)
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                return TranscriptionResult(
                    text=result.text,
                    confidence=1.0,  # Azure 不直接提供置信度
                    language=language if language != "auto" else "unknown",
                    duration=result.duration.total_seconds() if result.duration else 0.0,
                    engine=self.name,
                    metadata={
                        "result_id": result.result_id
                    }
                )
            elif result.reason == speechsdk.ResultReason.NoMatch:
                logger.warning("Azure STT: 未识别到语音")
                return TranscriptionResult(
                    text="",
                    confidence=0.0,
                    language=language if language != "auto" else "unknown",
                    duration=0.0,
                    engine=self.name
                )
            else:
                error_msg = f"Azure STT 识别失败: {result.reason}"
                logger.error(error_msg)
                raise RuntimeError(error_msg)
        
        finally:
            # 清理临时文件
            Path(temp_path).unlink(missing_ok=True)
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "auto",
        **kwargs
    ) -> AsyncIterator[str]:
        """流式转录
        
        Args:
            audio_stream: 音频数据流
            language: 语言代码
            **kwargs: 其他参数
            
        Yields:
            转录的文本片段
        """
        if not self._initialized:
            await self.initialize()
        
        import azure.cognitiveservices.speech as speechsdk
        
        # 设置语言
        if language != "auto":
            self._speech_config.speech_recognition_language = language
        
        # 创建推送流
        push_stream = speechsdk.audio.PushAudioInputStream()
        audio_config = speechsdk.AudioConfig(stream=push_stream)
        
        # 创建识别器
        recognizer = speechsdk.SpeechRecognizer(
            speech_config=self._speech_config,
            audio_config=audio_config
        )
        
        # 设置事件处理器
        results = []
        done = asyncio.Event()
        
        def recognized_handler(evt):
            if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
                results.append(evt.result.text)
        
        def session_stopped_handler(evt):
            done.set()
        
        recognizer.recognized.connect(recognized_handler)
        recognizer.session_stopped.connect(session_stopped_handler)
        
        # 开始连续识别
        await asyncio.to_thread(recognizer.start_continuous_recognition)
        
        try:
            # 推送音频数据
            async for chunk in audio_stream:
                push_stream.write(chunk)
            
            # 关闭流
            push_stream.close()
            
            # 等待识别完成
            await done.wait()
            
            # 返回结果
            for text in results:
                yield text
        
        finally:
            await asyncio.to_thread(recognizer.stop_continuous_recognition)
