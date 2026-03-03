"""
多平台支持

提供跨平台的音频处理和权限管理。
"""

import platform
import logging
from typing import Optional, Dict, Any
from enum import Enum

logger = logging.getLogger(__name__)


class Platform(Enum):
    """平台类型"""
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"
    IOS = "ios"
    ANDROID = "android"
    UNKNOWN = "unknown"


class PlatformDetector:
    """平台检测器"""
    
    @staticmethod
    def detect() -> Platform:
        """
        检测当前平台
        
        Returns:
            Platform: 平台类型
        """
        system = platform.system().lower()
        
        if system == "windows":
            return Platform.WINDOWS
        elif system == "darwin":
            # 区分 macOS 和 iOS
            if platform.machine().startswith("iP"):
                return Platform.IOS
            return Platform.MACOS
        elif system == "linux":
            # 检查是否是 Android
            try:
                import subprocess
                result = subprocess.run(
                    ["getprop", "ro.build.version.release"],
                    capture_output=True,
                    text=True,
                    timeout=1
                )
                if result.returncode == 0:
                    return Platform.ANDROID
            except (subprocess.SubprocessError, OSError) as e:
                logger.debug(f"检测 Android 平台失败: {e}")
            except Exception as e:
                logger.warning(f"未预期的错误: {e}")
                pass
            return Platform.LINUX
        else:
            return Platform.UNKNOWN
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        """
        获取平台信息
        
        Returns:
            Dict: 平台信息
        """
        return {
            "platform": PlatformDetector.detect().value,
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }


class PlatformAudioManager:
    """平台特定的音频管理器"""
    
    def __init__(self, platform_type: Optional[Platform] = None):
        """
        初始化平台音频管理器
        
        Args:
            platform_type: 平台类型（可选，自动检测）
        """
        self.platform = platform_type or PlatformDetector.detect()
        self._audio_backend = None
        
    async def initialize(self) -> None:
        """初始化音频后端"""
        if self.platform == Platform.WINDOWS:
            await self._init_windows()
        elif self.platform == Platform.MACOS:
            await self._init_macos()
        elif self.platform == Platform.LINUX:
            await self._init_linux()
        elif self.platform == Platform.IOS:
            await self._init_ios()
        elif self.platform == Platform.ANDROID:
            await self._init_android()
        else:
            logger.warning(f"未知平台: {self.platform}")
            await self._init_default()
    
    async def _init_windows(self) -> None:
        """初始化 Windows 音频"""
        logger.info("初始化 Windows 音频后端")
        # Windows 使用 PyAudio (WASAPI)
        self._audio_backend = "pyaudio"
    
    async def _init_macos(self) -> None:
        """初始化 macOS 音频"""
        logger.info("初始化 macOS 音频后端")
        # macOS 使用 PyAudio (CoreAudio)
        self._audio_backend = "pyaudio"
    
    async def _init_linux(self) -> None:
        """初始化 Linux 音频"""
        logger.info("初始化 Linux 音频后端")
        # Linux 使用 PyAudio (ALSA/PulseAudio)
        self._audio_backend = "pyaudio"
    
    async def _init_ios(self) -> None:
        """初始化 iOS 音频"""
        logger.info("初始化 iOS 音频后端")
        # iOS 使用 AVFoundation
        self._audio_backend = "avfoundation"
    
    async def _init_android(self) -> None:
        """初始化 Android 音频"""
        logger.info("初始化 Android 音频后端")
        # Android 使用 AudioRecord/AudioTrack
        self._audio_backend = "android"
    
    async def _init_default(self) -> None:
        """初始化默认音频"""
        logger.info("初始化默认音频后端")
        self._audio_backend = "pyaudio"
    
    def get_backend(self) -> str:
        """获取音频后端"""
        return self._audio_backend or "unknown"


class PlatformPermissionManager:
    """平台权限管理器"""
    
    def __init__(self, platform_type: Optional[Platform] = None):
        """
        初始化权限管理器
        
        Args:
            platform_type: 平台类型（可选，自动检测）
        """
        self.platform = platform_type or PlatformDetector.detect()
    
    async def request_microphone_permission(self) -> bool:
        """
        请求麦克风权限
        
        Returns:
            bool: 是否授权
        """
        if self.platform == Platform.WINDOWS:
            return await self._request_windows_microphone()
        elif self.platform == Platform.MACOS:
            return await self._request_macos_microphone()
        elif self.platform == Platform.LINUX:
            return await self._request_linux_microphone()
        elif self.platform == Platform.IOS:
            return await self._request_ios_microphone()
        elif self.platform == Platform.ANDROID:
            return await self._request_android_microphone()
        else:
            logger.warning(f"未知平台: {self.platform}")
            return True  # 假设已授权
    
    async def _request_windows_microphone(self) -> bool:
        """请求 Windows 麦克风权限"""
        # Windows 10+ 需要在设置中授权
        logger.info("Windows: 请在系统设置中授权麦克风访问")
        return True  # 假设已授权
    
    async def _request_macos_microphone(self) -> bool:
        """请求 macOS 麦克风权限"""
        # macOS 会自动弹出权限请求对话框
        logger.info("macOS: 系统将请求麦克风权限")
        return True  # PyAudio 会触发系统权限请求
    
    async def _request_linux_microphone(self) -> bool:
        """请求 Linux 麦克风权限"""
        # Linux 通常不需要特殊权限
        logger.info("Linux: 麦克风权限通常已授权")
        return True
    
    async def _request_ios_microphone(self) -> bool:
        """请求 iOS 麦克风权限"""
        # iOS 需要在 Info.plist 中声明并请求权限
        logger.info("iOS: 请在 Info.plist 中添加 NSMicrophoneUsageDescription")
        # 实际实现需要使用 Objective-C/Swift
        return True
    
    async def _request_android_microphone(self) -> bool:
        """请求 Android 麦克风权限"""
        # Android 需要在 AndroidManifest.xml 中声明并请求权限
        logger.info("Android: 请在 AndroidManifest.xml 中添加 RECORD_AUDIO 权限")
        # 实际实现需要使用 Java/Kotlin
        return True
    
    async def check_microphone_permission(self) -> bool:
        """
        检查麦克风权限
        
        Returns:
            bool: 是否已授权
        """
        # 简单实现：尝试打开音频设备
        try:
            import pyaudio
            p = pyaudio.PyAudio()
            
            # 尝试打开输入流
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024
            )
            stream.close()
            p.terminate()
            
            return True
        except Exception as e:
            logger.error(f"麦克风权限检查失败: {e}")
            return False


class PlatformOptimizer:
    """平台优化器"""
    
    def __init__(self, platform_type: Optional[Platform] = None):
        """
        初始化平台优化器
        
        Args:
            platform_type: 平台类型（可选，自动检测）
        """
        self.platform = platform_type or PlatformDetector.detect()
    
    def get_recommended_config(self) -> Dict[str, Any]:
        """
        获取推荐配置
        
        Returns:
            Dict: 推荐配置
        """
        if self.platform == Platform.WINDOWS:
            return self._get_windows_config()
        elif self.platform == Platform.MACOS:
            return self._get_macos_config()
        elif self.platform == Platform.LINUX:
            return self._get_linux_config()
        elif self.platform == Platform.IOS:
            return self._get_ios_config()
        elif self.platform == Platform.ANDROID:
            return self._get_android_config()
        else:
            return self._get_default_config()
    
    def _get_windows_config(self) -> Dict[str, Any]:
        """Windows 推荐配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 1024,
            "channels": 1,
            "stt_engine": "whisper",  # 本地优先
            "tts_engine": "native",   # 使用 SAPI
            "wake_detector": "simple",
        }
    
    def _get_macos_config(self) -> Dict[str, Any]:
        """macOS 推荐配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 1024,
            "channels": 1,
            "stt_engine": "whisper",
            "tts_engine": "native",  # 使用 NSSpeechSynthesizer
            "wake_detector": "porcupine",  # macOS 性能好，可用 Porcupine
        }
    
    def _get_linux_config(self) -> Dict[str, Any]:
        """Linux 推荐配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 1024,
            "channels": 1,
            "stt_engine": "whisper",
            "tts_engine": "native",  # 使用 espeak
            "wake_detector": "simple",
        }
    
    def _get_ios_config(self) -> Dict[str, Any]:
        """iOS 推荐配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 512,  # 更小的块大小
            "channels": 1,
            "stt_engine": "azure",  # 移动设备推荐云端
            "tts_engine": "azure",
            "wake_detector": "porcupine",
        }
    
    def _get_android_config(self) -> Dict[str, Any]:
        """Android 推荐配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 512,
            "channels": 1,
            "stt_engine": "google",  # Android 推荐 Google
            "tts_engine": "google",
            "wake_detector": "porcupine",
        }
    
    def _get_default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "sample_rate": 16000,
            "chunk_size": 1024,
            "channels": 1,
            "stt_engine": "whisper",
            "tts_engine": "native",
            "wake_detector": "simple",
        }
    
    def optimize_for_battery(self) -> Dict[str, Any]:
        """
        电池优化配置
        
        Returns:
            Dict: 优化配置
        """
        return {
            "sample_rate": 8000,  # 降低采样率
            "chunk_size": 2048,   # 增大块大小
            "stt_engine": "whisper",  # 本地处理
            "stt_model_size": "tiny",  # 小模型
            "tts_engine": "native",
            "wake_detector": "simple",
            "check_interval": 3.0,  # 增加检查间隔
        }
    
    def optimize_for_performance(self) -> Dict[str, Any]:
        """
        性能优化配置
        
        Returns:
            Dict: 优化配置
        """
        return {
            "sample_rate": 16000,
            "chunk_size": 512,  # 减小块大小，降低延迟
            "stt_engine": "azure",  # 云端，低延迟
            "tts_engine": "azure",
            "wake_detector": "porcupine",  # 专业检测器
            "check_interval": 1.0,
        }
