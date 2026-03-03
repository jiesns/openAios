"""TTS 引擎模块"""

from .base import TTSEngine, SynthesisResult, VoiceInfo
from .azure_engine import AzureTTSEngine
from .google_engine import GoogleTTSEngine
from .native_engine import NativeTTSEngine

__all__ = [
    "TTSEngine",
    "SynthesisResult",
    "VoiceInfo",
    "AzureTTSEngine",
    "GoogleTTSEngine",
    "NativeTTSEngine",
]
