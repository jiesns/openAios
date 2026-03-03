"""音频设备和流管理器"""

import logging
from typing import List, Dict, Optional, AsyncIterator
import asyncio

logger = logging.getLogger(__name__)


class AudioManager:
    """音频设备和流管理器
    
    管理音频输入输出设备，处理音频流的录制和播放。
    """
    
    def __init__(
        self,
        input_device: Optional[int] = None,
        output_device: Optional[int] = None,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024
    ):
        """初始化音频管理器
        
        Args:
            input_device: 输入设备索引（None 表示默认设备）
            output_device: 输出设备索引（None 表示默认设备）
            sample_rate: 采样率（Hz）
            channels: 声道数（1=单声道，2=立体声）
            chunk_size: 音频块大小（样本数）
        """
        self.input_device = input_device
        self.output_device = output_device
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        
        self._pyaudio = None
        self._stream = None
        self._recording = False
        
        logger.info(
            f"音频管理器初始化: sample_rate={sample_rate}, "
            f"channels={channels}, chunk_size={chunk_size}"
        )
    
    def _init_pyaudio(self):
        """延迟初始化 PyAudio"""
        if self._pyaudio is None:
            try:
                import pyaudio
                self._pyaudio = pyaudio.PyAudio()
                logger.info("PyAudio 初始化成功")
            except ImportError:
                logger.error("PyAudio 未安装，请运行: pip install pyaudio")
                raise
            except Exception as e:
                logger.error(f"PyAudio 初始化失败: {e}")
                raise
    
    def list_input_devices(self) -> List[Dict]:
        """列出所有输入设备
        
        Returns:
            设备信息列表，每个设备包含：
            - index: 设备索引
            - name: 设备名称
            - channels: 最大输入声道数
            - sample_rate: 默认采样率
        """
        self._init_pyaudio()
        
        devices = []
        for i in range(self._pyaudio.get_device_count()):
            info = self._pyaudio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels'],
                    'sample_rate': int(info['defaultSampleRate'])
                })
        
        logger.info(f"找到 {len(devices)} 个输入设备")
        return devices
    
    def list_output_devices(self) -> List[Dict]:
        """列出所有输出设备
        
        Returns:
            设备信息列表，每个设备包含：
            - index: 设备索引
            - name: 设备名称
            - channels: 最大输出声道数
            - sample_rate: 默认采样率
        """
        self._init_pyaudio()
        
        devices = []
        for i in range(self._pyaudio.get_device_count()):
            info = self._pyaudio.get_device_info_by_index(i)
            if info['maxOutputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxOutputChannels'],
                    'sample_rate': int(info['defaultSampleRate'])
                })
        
        logger.info(f"找到 {len(devices)} 个输出设备")
        return devices
    
    async def record_stream(
        self,
        duration: Optional[float] = None
    ) -> AsyncIterator[bytes]:
        """录制音频流
        
        Args:
            duration: 录制时长（秒），None 表示持续录制
            
        Yields:
            音频数据块（bytes）
        """
        self._init_pyaudio()
        
        import pyaudio
        
        # 打开音频流
        stream = self._pyaudio.open(
            format=pyaudio.paInt16,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            input_device_index=self.input_device,
            frames_per_buffer=self.chunk_size
        )
        
        self._recording = True
        logger.info("开始录制音频")
        
        try:
            if duration:
                # 录制指定时长
                chunks = int(self.sample_rate / self.chunk_size * duration)
                for _ in range(chunks):
                    if not self._recording:
                        break
                    data = await asyncio.to_thread(stream.read, self.chunk_size)
                    yield data
            else:
                # 持续录制
                while self._recording:
                    data = await asyncio.to_thread(stream.read, self.chunk_size)
                    yield data
        
        finally:
            stream.stop_stream()
            stream.close()
            self._recording = False
            logger.info("停止录制音频")
    
    def stop_recording(self):
        """停止录制"""
        self._recording = False
    
    async def play_stream(
        self,
        audio_stream: AsyncIterator[bytes]
    ) -> None:
        """播放音频流
        
        Args:
            audio_stream: 音频数据流
        """
        self._init_pyaudio()
        
        import pyaudio
        
        # 打开音频流
        stream = self._pyaudio.open(
            format=pyaudio.paInt16,
            channels=self.channels,
            rate=self.sample_rate,
            output=True,
            output_device_index=self.output_device,
            frames_per_buffer=self.chunk_size
        )
        
        logger.info("开始播放音频")
        
        try:
            async for chunk in audio_stream:
                await asyncio.to_thread(stream.write, chunk)
        
        finally:
            stream.stop_stream()
            stream.close()
            logger.info("停止播放音频")
    
    async def play_bytes(self, audio_data: bytes) -> None:
        """播放音频数据
        
        Args:
            audio_data: 音频数据（bytes）
        """
        async def data_stream():
            # 将数据分块
            for i in range(0, len(audio_data), self.chunk_size * 2):  # *2 for int16
                yield audio_data[i:i + self.chunk_size * 2]
        
        await self.play_stream(data_stream())
    
    def convert_format(
        self,
        audio_data: bytes,
        from_format: str,
        to_format: str
    ) -> bytes:
        """转换音频格式
        
        Args:
            audio_data: 音频数据
            from_format: 源格式（如 'wav', 'mp3'）
            to_format: 目标格式（如 'wav', 'mp3'）
            
        Returns:
            转换后的音频数据
        """
        try:
            from pydub import AudioSegment
            from io import BytesIO
            
            # 加载音频
            audio = AudioSegment.from_file(BytesIO(audio_data), format=from_format)
            
            # 导出为目标格式
            output = BytesIO()
            audio.export(output, format=to_format)
            
            logger.info(f"音频格式转换: {from_format} -> {to_format}")
            return output.getvalue()
        
        except ImportError:
            logger.error("pydub 未安装，请运行: pip install pydub")
            raise
        except Exception as e:
            logger.error(f"音频格式转换失败: {e}")
            raise
    
    def resample(
        self,
        audio_data: bytes,
        original_rate: int,
        target_rate: int
    ) -> bytes:
        """重采样音频
        
        Args:
            audio_data: 音频数据
            original_rate: 原始采样率
            target_rate: 目标采样率
            
        Returns:
            重采样后的音频数据
        """
        try:
            import numpy as np
            from scipy import signal
            
            # 将 bytes 转换为 numpy 数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # 重采样
            num_samples = int(len(audio_array) * target_rate / original_rate)
            resampled = signal.resample(audio_array, num_samples)
            
            # 转换回 bytes
            resampled_bytes = resampled.astype(np.int16).tobytes()
            
            logger.info(f"音频重采样: {original_rate}Hz -> {target_rate}Hz")
            return resampled_bytes
        
        except ImportError:
            logger.error("scipy 未安装，请运行: pip install scipy")
            raise
        except Exception as e:
            logger.error(f"音频重采样失败: {e}")
            raise
    
    def __del__(self):
        """清理资源"""
        if self._pyaudio:
            self._pyaudio.terminate()
