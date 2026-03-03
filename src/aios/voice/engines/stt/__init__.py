"""STT 引擎模块"""

from .base import STTEngine, TranscriptionResult
from .whisper_engine import WhisperSTTEngine
from .azure_engine import AzureSTTEngine
from .google_engine import GoogleSTTEngine

__all__ = [
    "STTEngine",
    "TranscriptionResult",
    "WhisperSTTEngine",
    "AzureSTTEngine",
    "GoogleSTTEngine",
]
