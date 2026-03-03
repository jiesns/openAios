"""
唤醒词检测器

提供唤醒词检测功能，支持后台持续监听。
"""

import asyncio
import logging
from typing import Optional, Callable, List
from pathlib import Path
import threading

logger = logging.getLogger(__name__)


class WakeWordDetector:
    """唤醒词检测器"""
    
    def __init__(
        self,
        wake_words: Optional[List[str]] = None,
        sensitivity: float = 0.5,
        audio_gain: float = 1.0
    ):
        """
        初始化唤醒词检测器
        
        Args:
            wake_words: 唤醒词列表（如 ["hey aios", "小爱"]）
            sensitivity: 灵敏度（0.0-1.0，默认 0.5）
            audio_gain: 音频增益（默认 1.0）
        """
        self.wake_words = wake_words or ["hey aios"]
        self.sensitivity = sensitivity
        self.audio_gain = audio_gain
        self._porcupine = None
        self._is_listening = False
        self._callback = None
        self._audio_stream = None
        self._listen_thread = None
        
    async def initialize(self) -> None:
        """初始化检测器"""
        try:
            # 尝试使用 Porcupine
            try:
                import pvporcupine
                
                # 创建 Porcupine 实例
                # 注意：需要 Picovoice Access Key
                access_key = self._get_access_key()
                
                if access_key:
                    self._porcupine = pvporcupine.create(
                        access_key=access_key,
                        keywords=self.wake_words,
                        sensitivities=[self.sensitivity] * len(self.wake_words)
                    )
                    logger.info(f"Porcupine 唤醒词检测器初始化成功 (keywords={self.wake_words})")
                else:
                    logger.warning("未设置 Picovoice Access Key，使用简单检测器")
                    self._porcupine = None
                    
            except ImportError:
                logger.warning("未安装 pvporcupine，使用简单检测器")
                self._porcupine = None
            
            # 如果没有 Porcupine，使用简单的关键词检测
            if not self._porcupine:
                logger.info(f"使用简单唤醒词检测器 (keywords={self.wake_words})")
                
        except Exception as e:
            logger.error(f"唤醒词检测器初始化失败: {e}")
            raise
    
    def _get_access_key(self) -> Optional[str]:
        """获取 Picovoice Access Key"""
        import os
        
        # 从环境变量获取
        access_key = os.getenv("PICOVOICE_ACCESS_KEY")
        
        # 从配置文件获取
        if not access_key:
            config_file = Path.home() / ".aios" / "picovoice.key"
            if config_file.exists():
                access_key = config_file.read_text().strip()
        
        return access_key
    
    async def start_listening(
        self,
        callback: Callable[[str], None]
    ) -> None:
        """
        开始监听唤醒词
        
        Args:
            callback: 检测到唤醒词时的回调函数
        """
        if self._is_listening:
            logger.warning("已在监听中")
            return
        
        self._callback = callback
        self._is_listening = True
        
        if self._porcupine:
            # 使用 Porcupine 检测
            await self._listen_with_porcupine()
        else:
            # 使用简单检测
            await self._listen_with_simple_detector()
    
    async def _listen_with_porcupine(self) -> None:
        """使用 Porcupine 监听"""
        try:
            import pyaudio
            
            # 创建音频流
            pa = pyaudio.PyAudio()
            audio_stream = pa.open(
                rate=self._porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self._porcupine.frame_length
            )
            
            logger.info("开始监听唤醒词（Porcupine）...")
            
            while self._is_listening:
                # 读取音频数据
                pcm = audio_stream.read(self._porcupine.frame_length, exception_on_overflow=False)
                pcm = [int.from_bytes(pcm[i:i+2], byteorder='little', signed=True) 
                       for i in range(0, len(pcm), 2)]
                
                # 检测唤醒词
                keyword_index = self._porcupine.process(pcm)
                
                if keyword_index >= 0:
                    wake_word = self.wake_words[keyword_index]
                    logger.info(f"检测到唤醒词: {wake_word}")
                    
                    if self._callback:
                        # 在新线程中调用回调，避免阻塞
                        threading.Thread(
                            target=self._callback,
                            args=(wake_word,)
                        ).start()
                
                # 短暂休眠，避免 CPU 占用过高
                await asyncio.sleep(0.01)
            
            # 清理
            audio_stream.close()
            pa.terminate()
            
        except Exception as e:
            logger.error(f"Porcupine 监听失败: {e}")
            self._is_listening = False
    
    async def _listen_with_simple_detector(self) -> None:
        """使用简单检测器监听"""
        try:
            from .utils import AudioManager
            from .stt_manager import STTManager
            from .engines.stt import WhisperSTTEngine
            
            # 创建音频管理器
            audio_manager = AudioManager(sample_rate=16000, chunk_size=1024)
            
            # 创建 STT 管理器（用于识别）
            stt = STTManager(engine="whisper", language="zh-CN")
            stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
            await stt.initialize()
            
            logger.info("开始监听唤醒词（简单检测器）...")
            
            while self._is_listening:
                # 录制 2 秒音频
                audio_data = bytearray()
                duration = 2.0  # 秒
                chunks = int(duration * 16000 / 1024)
                
                async for chunk in audio_manager.record_stream():
                    audio_data.extend(chunk)
                    chunks -= 1
                    if chunks <= 0:
                        break
                
                # 转录音频
                result = await stt.transcribe(bytes(audio_data))
                text = result.text.lower().strip()
                
                # 检查是否包含唤醒词
                for wake_word in self.wake_words:
                    if wake_word.lower() in text:
                        logger.info(f"检测到唤醒词: {wake_word} (识别文本: {text})")
                        
                        if self._callback:
                            # 在新线程中调用回调
                            threading.Thread(
                                target=self._callback,
                                args=(wake_word,)
                            ).start()
                        break
                
                # 短暂休眠
                await asyncio.sleep(0.1)
            
            # 清理
            await stt.cleanup()
            
        except Exception as e:
            logger.error(f"简单检测器监听失败: {e}")
            self._is_listening = False
    
    async def stop_listening(self) -> None:
        """停止监听"""
        if not self._is_listening:
            return
        
        logger.info("停止监听唤醒词")
        self._is_listening = False
        
        # 等待监听线程结束
        await asyncio.sleep(0.5)
    
    def is_listening(self) -> bool:
        """是否正在监听"""
        return self._is_listening
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            # 停止监听
            await self.stop_listening()
            
            # 清理 Porcupine
            if self._porcupine:
                self._porcupine.delete()
                self._porcupine = None
            
            logger.info("唤醒词检测器已清理")
            
        except Exception as e:
            logger.error(f"唤醒词检测器清理失败: {e}")


class SimpleWakeWordDetector:
    """
    简单的唤醒词检测器
    
    基于关键词匹配，不需要额外的依赖。
    适合开发和测试使用。
    """
    
    def __init__(
        self,
        wake_words: Optional[List[str]] = None,
        check_interval: float = 2.0
    ):
        """
        初始化简单检测器
        
        Args:
            wake_words: 唤醒词列表
            check_interval: 检查间隔（秒）
        """
        self.wake_words = wake_words or ["hey aios"]
        self.check_interval = check_interval
        self._is_listening = False
        self._callback = None
        self._stt = None
        
    async def initialize(self) -> None:
        """初始化检测器"""
        from .stt_manager import STTManager
        from .engines.stt import WhisperSTTEngine
        
        # 创建 STT 管理器
        self._stt = STTManager(engine="whisper", language="zh-CN")
        self._stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        await self._stt.initialize()
        
        logger.info(f"简单唤醒词检测器初始化成功 (keywords={self.wake_words})")
    
    async def start_listening(
        self,
        callback: Callable[[str], None]
    ) -> None:
        """开始监听"""
        if self._is_listening:
            return
        
        self._callback = callback
        self._is_listening = True
        
        logger.info("开始监听唤醒词...")
        
        from .utils import AudioManager
        
        audio_manager = AudioManager(sample_rate=16000)
        
        while self._is_listening:
            try:
                # 录制音频
                audio_data = bytearray()
                duration = self.check_interval
                chunks = int(duration * 16000 / 1024)
                
                async for chunk in audio_manager.record_stream():
                    audio_data.extend(chunk)
                    chunks -= 1
                    if chunks <= 0:
                        break
                
                # 转录
                result = await self._stt.transcribe(bytes(audio_data))
                text = result.text.lower().strip()
                
                # 检查唤醒词
                for wake_word in self.wake_words:
                    if wake_word.lower() in text:
                        logger.info(f"检测到唤醒词: {wake_word}")
                        
                        if self._callback:
                            self._callback(wake_word)
                        break
                
            except Exception as e:
                logger.error(f"监听出错: {e}")
                await asyncio.sleep(1.0)
    
    async def stop_listening(self) -> None:
        """停止监听"""
        self._is_listening = False
        logger.info("停止监听唤醒词")
    
    def is_listening(self) -> bool:
        """是否正在监听"""
        return self._is_listening
    
    async def cleanup(self) -> None:
        """清理资源"""
        await self.stop_listening()
        
        if self._stt:
            await self._stt.cleanup()
            self._stt = None
        
        logger.info("简单唤醒词检测器已清理")
