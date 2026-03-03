"""Whisper STT 引擎"""

import asyncio
import logging
from typing import AsyncIterator, Optional
import tempfile
from pathlib import Path

from .base import STTEngine, TranscriptionResult

logger = logging.getLogger(__name__)


class WhisperSTTEngine(STTEngine):
    """OpenAI Whisper STT 引擎
    
    支持本地 Whisper 模型进行语音识别。
    """
    
    def __init__(
        self,
        model_size: str = "base",
        device: str = "cpu",
        compute_type: str = "int8",
        **config
    ):
        """初始化 Whisper 引擎
        
        Args:
            model_size: 模型大小 (tiny, base, small, medium, large)
            device: 设备 (cpu, cuda)
            compute_type: 计算类型 (int8, float16, float32)
            **config: 其他配置
        """
        super().__init__(**config)
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self._model = None
    
    @property
    def name(self) -> str:
        return "whisper"
    
    async def initialize(self) -> None:
        """初始化 Whisper 模型"""
        if self._initialized:
            return
        
        try:
            # 尝试使用 faster-whisper（更快）
            from faster_whisper import WhisperModel
            
            logger.info(f"加载 Whisper 模型: {self.model_size}")
            self._model = await asyncio.to_thread(
                WhisperModel,
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            self._use_faster = True
            logger.info("使用 faster-whisper")
            
        except ImportError:
            # 降级到标准 whisper
            try:
                import whisper
                
                logger.info(f"加载标准 Whisper 模型: {self.model_size}")
                self._model = await asyncio.to_thread(
                    whisper.load_model,
                    self.model_size,
                    device=self.device
                )
                self._use_faster = False
                logger.info("使用标准 whisper")
                
            except ImportError:
                logger.error(
                    "Whisper 未安装。请安装: "
                    "pip install openai-whisper 或 pip install faster-whisper"
                )
                raise
        
        self._initialized = True
        logger.info(f"Whisper 引擎初始化完成: {self.model_size}")
    
    async def transcribe(
        self,
        audio_data: bytes,
        language: str = "auto",
        **kwargs
    ) -> TranscriptionResult:
        """转录音频
        
        Args:
            audio_data: 音频数据
            language: 语言代码（如 "zh", "en"）
            **kwargs: 其他参数
            
        Returns:
            转录结果
        """
        if not self._initialized:
            await self.initialize()
        
        # 将音频数据写入临时文件
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_data)
            temp_path = f.name
        
        try:
            if self._use_faster:
                result = await self._transcribe_faster(temp_path, language)
            else:
                result = await self._transcribe_standard(temp_path, language)
            
            return result
        
        finally:
            # 清理临时文件
            Path(temp_path).unlink(missing_ok=True)
    
    async def _transcribe_faster(
        self,
        audio_path: str,
        language: str
    ) -> TranscriptionResult:
        """使用 faster-whisper 转录"""
        lang = None if language == "auto" else language
        
        segments, info = await asyncio.to_thread(
            self._model.transcribe,
            audio_path,
            language=lang
        )
        
        # 合并所有片段
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text)
        
        text = " ".join(text_parts).strip()
        
        return TranscriptionResult(
            text=text,
            confidence=1.0,  # faster-whisper 不提供置信度
            language=info.language,
            duration=info.duration,
            engine=self.name,
            metadata={
                "model_size": self.model_size,
                "language_probability": info.language_probability
            }
        )
    
    async def _transcribe_standard(
        self,
        audio_path: str,
        language: str
    ) -> TranscriptionResult:
        """使用标准 whisper 转录"""
        options = {}
        if language != "auto":
            options["language"] = language
        
        result = await asyncio.to_thread(
            self._model.transcribe,
            audio_path,
            **options
        )
        
        return TranscriptionResult(
            text=result["text"].strip(),
            confidence=1.0,  # 标准 whisper 不提供置信度
            language=result.get("language", language),
            duration=0.0,  # 标准 whisper 不提供时长
            engine=self.name,
            metadata={
                "model_size": self.model_size,
                "segments": len(result.get("segments", []))
            }
        )
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "auto",
        **kwargs
    ) -> AsyncIterator[str]:
        """流式转录（Whisper 不支持真正的流式，这里模拟）
        
        Args:
            audio_stream: 音频数据流
            language: 语言代码
            **kwargs: 其他参数
            
        Yields:
            转录的文本片段
        """
        # 收集音频数据
        audio_chunks = []
        async for chunk in audio_stream:
            audio_chunks.append(chunk)
        
        # 批量转录
        audio_data = b"".join(audio_chunks)
        result = await self.transcribe(audio_data, language, **kwargs)
        
        # 返回结果
        yield result.text
