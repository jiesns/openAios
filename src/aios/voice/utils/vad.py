"""语音活动检测（Voice Activity Detection）"""

import logging
from typing import Optional, List
import asyncio

logger = logging.getLogger(__name__)


class VAD:
    """语音活动检测器
    
    检测音频流中的语音片段，过滤静音部分。
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        frame_duration_ms: int = 30,
        aggressiveness: int = 2,
        silence_duration_ms: int = 1000
    ):
        """初始化 VAD
        
        Args:
            sample_rate: 采样率（Hz），必须是 8000、16000、32000 或 48000
            frame_duration_ms: 帧时长（毫秒），必须是 10、20 或 30
            aggressiveness: 激进程度（0-3），越高越激进
            silence_duration_ms: 静音持续时长（毫秒），超过此时长认为语音结束
        """
        self.sample_rate = sample_rate
        self.frame_duration_ms = frame_duration_ms
        self.aggressiveness = aggressiveness
        self.silence_duration_ms = silence_duration_ms
        
        # 计算帧大小（字节数）
        self.frame_size = int(sample_rate * frame_duration_ms / 1000) * 2  # *2 for int16
        
        # 计算静音帧数
        self.silence_frames = int(silence_duration_ms / frame_duration_ms)
        
        self._vad = None
        self._init_vad()
        
        logger.info(
            f"VAD 初始化: sample_rate={sample_rate}, "
            f"frame_duration={frame_duration_ms}ms, "
            f"aggressiveness={aggressiveness}"
        )
    
    def _init_vad(self):
        """初始化 WebRTC VAD"""
        try:
            import webrtcvad
            self._vad = webrtcvad.Vad(self.aggressiveness)
            logger.info("WebRTC VAD 初始化成功")
        except ImportError:
            logger.warning(
                "webrtcvad 未安装，将使用简单的能量检测。"
                "建议安装: pip install webrtcvad"
            )
            self._vad = None
    
    def is_speech(self, frame: bytes) -> bool:
        """检测音频帧是否包含语音
        
        Args:
            frame: 音频帧数据（bytes）
            
        Returns:
            是否包含语音
        """
        if self._vad:
            try:
                return self._vad.is_speech(frame, self.sample_rate)
            except Exception as e:
                logger.warning(f"VAD 检测失败，使用能量检测: {e}")
                return self._energy_based_detection(frame)
        else:
            return self._energy_based_detection(frame)
    
    def _energy_based_detection(self, frame: bytes) -> bool:
        """基于能量的简单语音检测
        
        Args:
            frame: 音频帧数据
            
        Returns:
            是否包含语音
        """
        import numpy as np
        
        # 将 bytes 转换为 numpy 数组
        audio_array = np.frombuffer(frame, dtype=np.int16)
        
        # 计算能量（RMS）
        energy = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))
        
        # 简单的阈值检测（可以根据实际情况调整）
        threshold = 500
        return energy > threshold
    
    async def extract_speech_segments(
        self,
        audio_stream,
        max_segment_duration: Optional[float] = None
    ) -> List[bytes]:
        """从音频流中提取语音片段
        
        Args:
            audio_stream: 音频数据流（AsyncIterator[bytes]）
            max_segment_duration: 最大片段时长（秒），None 表示无限制
            
        Returns:
            语音片段列表
        """
        segments = []
        current_segment = []
        silence_count = 0
        is_speaking = False
        frame_count = 0
        
        max_frames = None
        if max_segment_duration:
            max_frames = int(max_segment_duration * 1000 / self.frame_duration_ms)
        
        logger.info("开始提取语音片段")
        
        async for chunk in audio_stream:
            # 将数据分成帧
            for i in range(0, len(chunk), self.frame_size):
                frame = chunk[i:i + self.frame_size]
                
                # 确保帧大小正确
                if len(frame) < self.frame_size:
                    continue
                
                # 检测是否包含语音
                has_speech = self.is_speech(frame)
                
                if has_speech:
                    # 检测到语音
                    if not is_speaking:
                        logger.debug("检测到语音开始")
                        is_speaking = True
                    
                    current_segment.append(frame)
                    silence_count = 0
                    frame_count += 1
                    
                    # 检查是否达到最大时长
                    if max_frames and frame_count >= max_frames:
                        logger.debug("达到最大片段时长")
                        segments.append(b''.join(current_segment))
                        current_segment = []
                        is_speaking = False
                        frame_count = 0
                
                else:
                    # 未检测到语音
                    if is_speaking:
                        current_segment.append(frame)
                        silence_count += 1
                        
                        # 检查静音是否足够长
                        if silence_count >= self.silence_frames:
                            logger.debug("检测到语音结束")
                            segments.append(b''.join(current_segment))
                            current_segment = []
                            is_speaking = False
                            silence_count = 0
                            frame_count = 0
        
        # 处理最后一个片段
        if current_segment:
            segments.append(b''.join(current_segment))
        
        logger.info(f"提取了 {len(segments)} 个语音片段")
        return segments
    
    def detect_silence_timeout(
        self,
        audio_data: bytes,
        timeout_ms: int = 2000
    ) -> bool:
        """检测音频中是否有超过指定时长的静音
        
        Args:
            audio_data: 音频数据
            timeout_ms: 超时时长（毫秒）
            
        Returns:
            是否超时
        """
        silence_count = 0
        timeout_frames = int(timeout_ms / self.frame_duration_ms)
        
        # 将数据分成帧
        for i in range(0, len(audio_data), self.frame_size):
            frame = audio_data[i:i + self.frame_size]
            
            if len(frame) < self.frame_size:
                continue
            
            if not self.is_speech(frame):
                silence_count += 1
                if silence_count >= timeout_frames:
                    return True
            else:
                silence_count = 0
        
        return False


class SimpleVAD:
    """简单的 VAD 实现（不依赖外部库）
    
    使用能量和过零率进行语音检测。
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        frame_duration_ms: int = 30,
        energy_threshold: float = 500,
        zcr_threshold: float = 0.1
    ):
        """初始化简单 VAD
        
        Args:
            sample_rate: 采样率
            frame_duration_ms: 帧时长（毫秒）
            energy_threshold: 能量阈值
            zcr_threshold: 过零率阈值
        """
        self.sample_rate = sample_rate
        self.frame_duration_ms = frame_duration_ms
        self.energy_threshold = energy_threshold
        self.zcr_threshold = zcr_threshold
        
        self.frame_size = int(sample_rate * frame_duration_ms / 1000) * 2
        
        logger.info(
            f"简单 VAD 初始化: energy_threshold={energy_threshold}, "
            f"zcr_threshold={zcr_threshold}"
        )
    
    def is_speech(self, frame: bytes) -> bool:
        """检测音频帧是否包含语音
        
        Args:
            frame: 音频帧数据
            
        Returns:
            是否包含语音
        """
        import numpy as np
        
        # 将 bytes 转换为 numpy 数组
        audio_array = np.frombuffer(frame, dtype=np.int16).astype(np.float32)
        
        # 计算能量（RMS）
        energy = np.sqrt(np.mean(audio_array ** 2))
        
        # 计算过零率
        zero_crossings = np.sum(np.abs(np.diff(np.sign(audio_array)))) / 2
        zcr = zero_crossings / len(audio_array)
        
        # 同时满足能量和过零率条件
        return energy > self.energy_threshold and zcr > self.zcr_threshold
