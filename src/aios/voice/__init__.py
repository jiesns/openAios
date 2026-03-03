"""
AIOS v2 语音交互系统

提供语音输入（STT）、语音输出（TTS）和完整的语音助手能力。
"""

__version__ = "0.4.0"

from .stt_manager import STTManager
from .tts_manager import TTSManager
from .assistant import VoiceAssistant, VoiceSession, AssistantState
from .wake_word import WakeWordDetector, SimpleWakeWordDetector
from .config import ConfigManager, VoiceConfig

__all__ = [
    "STTManager",
    "TTSManager",
    "VoiceAssistant",
    "VoiceSession",
    "AssistantState",
    "WakeWordDetector",
    "SimpleWakeWordDetector",
    "ConfigManager",
    "VoiceConfig",
]
