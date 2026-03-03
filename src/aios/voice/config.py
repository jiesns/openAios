"""
语音交互系统配置管理

提供配置加载、保存和验证功能。
"""

import os
import yaml
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict, field

logger = logging.getLogger(__name__)


@dataclass
class STTConfig:
    """STT 配置"""
    engine: str = "whisper"
    language: str = "zh-CN"
    model_size: str = "base"  # Whisper
    api_key: Optional[str] = None  # Azure/Google
    region: Optional[str] = None  # Azure
    credentials_path: Optional[str] = None  # Google
    
    def validate(self) -> bool:
        """验证配置"""
        if self.engine not in ["whisper", "azure", "google"]:
            logger.error(f"无效的 STT 引擎: {self.engine}")
            return False
        
        if self.engine == "azure" and (not self.api_key or not self.region):
            logger.error("Azure STT 需要 api_key 和 region")
            return False
        
        if self.engine == "google" and not self.credentials_path:
            logger.error("Google STT 需要 credentials_path")
            return False
        
        return True


@dataclass
class TTSConfig:
    """TTS 配置"""
    engine: str = "native"
    voice: Optional[str] = None
    rate: float = 1.0
    pitch: float = 0.0
    volume: float = 1.0
    api_key: Optional[str] = None  # Azure
    region: Optional[str] = None  # Azure
    credentials_path: Optional[str] = None  # Google
    
    def validate(self) -> bool:
        """验证配置"""
        if self.engine not in ["native", "azure", "google"]:
            logger.error(f"无效的 TTS 引擎: {self.engine}")
            return False
        
        if self.rate < 0.25 or self.rate > 4.0:
            logger.error(f"无效的语速: {self.rate} (应在 0.25-4.0 之间)")
            return False
        
        if self.engine == "azure" and (not self.api_key or not self.region):
            logger.error("Azure TTS 需要 api_key 和 region")
            return False
        
        if self.engine == "google" and not self.credentials_path:
            logger.error("Google TTS 需要 credentials_path")
            return False
        
        return True


@dataclass
class WakeWordConfig:
    """唤醒词配置"""
    enabled: bool = True
    detector_type: str = "simple"  # simple, porcupine
    wake_words: List[str] = field(default_factory=lambda: ["hey aios", "小爱"])
    sensitivity: float = 0.5
    check_interval: float = 2.0  # 简单检测器
    access_key: Optional[str] = None  # Porcupine
    
    def validate(self) -> bool:
        """验证配置"""
        if self.detector_type not in ["simple", "porcupine"]:
            logger.error(f"无效的检测器类型: {self.detector_type}")
            return False
        
        if self.sensitivity < 0.0 or self.sensitivity > 1.0:
            logger.error(f"无效的灵敏度: {self.sensitivity} (应在 0.0-1.0 之间)")
            return False
        
        if not self.wake_words:
            logger.error("至少需要一个唤醒词")
            return False
        
        if self.detector_type == "porcupine" and not self.access_key:
            logger.warning("Porcupine 需要 access_key，将降级到简单检测器")
        
        return True


@dataclass
class AssistantConfig:
    """助手配置"""
    command_timeout: float = 5.0
    context_window: int = 5
    auto_start: bool = False
    offline_mode: bool = False
    
    def validate(self) -> bool:
        """验证配置"""
        if self.command_timeout < 1.0 or self.command_timeout > 30.0:
            logger.error(f"无效的指令超时: {self.command_timeout} (应在 1.0-30.0 之间)")
            return False
        
        if self.context_window < 0 or self.context_window > 100:
            logger.error(f"无效的上下文窗口: {self.context_window} (应在 0-100 之间)")
            return False
        
        return True


@dataclass
class AudioConfig:
    """音频配置"""
    sample_rate: int = 16000
    chunk_size: int = 1024
    channels: int = 1
    input_device: Optional[int] = None
    output_device: Optional[int] = None
    
    def validate(self) -> bool:
        """验证配置"""
        if self.sample_rate not in [8000, 16000, 22050, 44100, 48000]:
            logger.error(f"无效的采样率: {self.sample_rate}")
            return False
        
        if self.channels not in [1, 2]:
            logger.error(f"无效的通道数: {self.channels}")
            return False
        
        return True


@dataclass
class VoiceConfig:
    """语音交互系统配置"""
    stt: STTConfig = field(default_factory=STTConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    wake_word: WakeWordConfig = field(default_factory=WakeWordConfig)
    assistant: AssistantConfig = field(default_factory=AssistantConfig)
    audio: AudioConfig = field(default_factory=AudioConfig)
    
    def validate(self) -> bool:
        """验证所有配置"""
        return (
            self.stt.validate() and
            self.tts.validate() and
            self.wake_word.validate() and
            self.assistant.validate() and
            self.audio.validate()
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VoiceConfig':
        """从字典创建"""
        return cls(
            stt=STTConfig(**data.get('stt', {})),
            tts=TTSConfig(**data.get('tts', {})),
            wake_word=WakeWordConfig(**data.get('wake_word', {})),
            assistant=AssistantConfig(**data.get('assistant', {})),
            audio=AudioConfig(**data.get('audio', {}))
        )


class ConfigManager:
    """配置管理器"""
    
    DEFAULT_CONFIG_PATHS = [
        Path.home() / ".aios" / "voice.yaml",  # 用户配置
        Path.cwd() / "config" / "voice.yaml",  # 项目配置
        Path.cwd() / "voice.yaml",             # 当前目录
    ]
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径（可选）
        """
        self.config_path = config_path
        self._config: Optional[VoiceConfig] = None
    
    def load(self, config_path: Optional[Path] = None) -> VoiceConfig:
        """
        加载配置
        
        Args:
            config_path: 配置文件路径（可选）
        
        Returns:
            VoiceConfig: 配置对象
        """
        # 确定配置文件路径
        if config_path:
            self.config_path = config_path
        
        if not self.config_path:
            # 尝试默认路径
            for path in self.DEFAULT_CONFIG_PATHS:
                if path.exists():
                    self.config_path = path
                    break
        
        # 加载配置
        if self.config_path and self.config_path.exists():
            logger.info(f"从 {self.config_path} 加载配置")
            
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    if self.config_path.suffix in ['.yaml', '.yml']:
                        data = yaml.safe_load(f)
                    elif self.config_path.suffix == '.json':
                        data = json.load(f)
                    else:
                        logger.error(f"不支持的配置文件格式: {self.config_path.suffix}")
                        data = {}
                
                self._config = VoiceConfig.from_dict(data)
                
            except Exception as e:
                logger.error(f"加载配置失败: {e}")
                self._config = VoiceConfig()
        else:
            logger.info("使用默认配置")
            self._config = VoiceConfig()
        
        # 从环境变量覆盖
        self._load_from_env()
        
        # 验证配置
        if not self._config.validate():
            logger.warning("配置验证失败，使用默认配置")
            self._config = VoiceConfig()
        
        return self._config
    
    def _load_from_env(self) -> None:
        """从环境变量加载配置"""
        if not self._config:
            return
        
        # STT
        if os.getenv("AIOS_STT_ENGINE"):
            self._config.stt.engine = os.getenv("AIOS_STT_ENGINE")
        if os.getenv("AIOS_STT_LANGUAGE"):
            self._config.stt.language = os.getenv("AIOS_STT_LANGUAGE")
        if os.getenv("AZURE_SPEECH_KEY"):
            self._config.stt.api_key = os.getenv("AZURE_SPEECH_KEY")
        if os.getenv("AZURE_SPEECH_REGION"):
            self._config.stt.region = os.getenv("AZURE_SPEECH_REGION")
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            self._config.stt.credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        # TTS
        if os.getenv("AIOS_TTS_ENGINE"):
            self._config.tts.engine = os.getenv("AIOS_TTS_ENGINE")
        if os.getenv("AIOS_TTS_VOICE"):
            self._config.tts.voice = os.getenv("AIOS_TTS_VOICE")
        
        # Wake Word
        if os.getenv("PICOVOICE_ACCESS_KEY"):
            self._config.wake_word.access_key = os.getenv("PICOVOICE_ACCESS_KEY")
        
        logger.info("已从环境变量加载配置")
    
    def save(self, config_path: Optional[Path] = None) -> bool:
        """
        保存配置
        
        Args:
            config_path: 配置文件路径（可选）
        
        Returns:
            bool: 是否成功
        """
        if not self._config:
            logger.error("没有配置可保存")
            return False
        
        # 确定保存路径
        save_path = config_path or self.config_path
        
        if not save_path:
            # 使用默认路径
            save_path = self.DEFAULT_CONFIG_PATHS[0]
        
        # 创建目录
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # 保存配置
            with open(save_path, 'w', encoding='utf-8') as f:
                if save_path.suffix in ['.yaml', '.yml']:
                    yaml.dump(self._config.to_dict(), f, default_flow_style=False, allow_unicode=True)
                elif save_path.suffix == '.json':
                    json.dump(self._config.to_dict(), f, indent=2, ensure_ascii=False)
                else:
                    logger.error(f"不支持的配置文件格式: {save_path.suffix}")
                    return False
            
            logger.info(f"配置已保存到 {save_path}")
            self.config_path = save_path
            return True
            
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
            return False
    
    def get_config(self) -> VoiceConfig:
        """获取当前配置"""
        if not self._config:
            return self.load()
        return self._config
    
    def update_config(self, **kwargs) -> None:
        """
        更新配置
        
        Args:
            **kwargs: 配置参数
        """
        if not self._config:
            self._config = VoiceConfig()
        
        # 更新配置
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
        
        logger.info("配置已更新")
    
    @staticmethod
    def create_default_config(config_path: Path) -> bool:
        """
        创建默认配置文件
        
        Args:
            config_path: 配置文件路径
        
        Returns:
            bool: 是否成功
        """
        config = VoiceConfig()
        manager = ConfigManager(config_path)
        manager._config = config
        return manager.save()
