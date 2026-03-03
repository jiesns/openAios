"""音频质量优化工具"""

import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)


class AudioQualityEnhancer:
    """音频质量增强器
    
    提供噪音抑制、回声消除、自动增益控制等功能。
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        enable_noise_reduction: bool = True,
        enable_agc: bool = True
    ):
        """初始化音频质量增强器
        
        Args:
            sample_rate: 采样率
            enable_noise_reduction: 是否启用噪音抑制
            enable_agc: 是否启用自动增益控制
        """
        self.sample_rate = sample_rate
        self.enable_noise_reduction = enable_noise_reduction
        self.enable_agc = enable_agc
        
        logger.info(
            f"音频质量增强器初始化: sample_rate={sample_rate}, "
            f"noise_reduction={enable_noise_reduction}, agc={enable_agc}"
        )
    
    def reduce_noise(
        self,
        audio_data: bytes,
        noise_profile: Optional[bytes] = None
    ) -> bytes:
        """噪音抑制
        
        Args:
            audio_data: 音频数据
            noise_profile: 噪音配置文件（可选）
            
        Returns:
            降噪后的音频数据
        """
        if not self.enable_noise_reduction:
            return audio_data
        
        try:
            import noisereduce as nr
            
            # 将 bytes 转换为 numpy 数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            
            # 归一化
            audio_array = audio_array / 32768.0
            
            # 降噪
            if noise_profile:
                noise_array = np.frombuffer(noise_profile, dtype=np.int16).astype(np.float32)
                noise_array = noise_array / 32768.0
                reduced = nr.reduce_noise(
                    y=audio_array,
                    sr=self.sample_rate,
                    y_noise=noise_array
                )
            else:
                reduced = nr.reduce_noise(
                    y=audio_array,
                    sr=self.sample_rate
                )
            
            # 转换回 int16
            reduced = (reduced * 32768.0).astype(np.int16)
            
            logger.debug("噪音抑制完成")
            return reduced.tobytes()
        
        except ImportError:
            logger.warning(
                "noisereduce 未安装，跳过噪音抑制。"
                "建议安装: pip install noisereduce"
            )
            return audio_data
        except Exception as e:
            logger.error(f"噪音抑制失败: {e}")
            return audio_data
    
    def apply_agc(
        self,
        audio_data: bytes,
        target_level: float = 0.5,
        max_gain: float = 10.0
    ) -> bytes:
        """自动增益控制（AGC）
        
        Args:
            audio_data: 音频数据
            target_level: 目标电平（0-1）
            max_gain: 最大增益
            
        Returns:
            增益调整后的音频数据
        """
        if not self.enable_agc:
            return audio_data
        
        try:
            # 将 bytes 转换为 numpy 数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            
            # 归一化
            audio_array = audio_array / 32768.0
            
            # 计算当前电平（RMS）
            current_level = np.sqrt(np.mean(audio_array ** 2))
            
            if current_level > 0:
                # 计算所需增益
                gain = target_level / current_level
                gain = min(gain, max_gain)  # 限制最大增益
                
                # 应用增益
                audio_array = audio_array * gain
                
                # 限幅
                audio_array = np.clip(audio_array, -1.0, 1.0)
                
                logger.debug(f"AGC 应用增益: {gain:.2f}x")
            
            # 转换回 int16
            audio_array = (audio_array * 32768.0).astype(np.int16)
            
            return audio_array.tobytes()
        
        except Exception as e:
            logger.error(f"AGC 失败: {e}")
            return audio_data
    
    def remove_echo(
        self,
        audio_data: bytes,
        reference_data: Optional[bytes] = None
    ) -> bytes:
        """回声消除
        
        Args:
            audio_data: 音频数据
            reference_data: 参考信号（播放的音频）
            
        Returns:
            回声消除后的音频数据
        """
        # 简单的回声消除实现
        # 实际应用中可能需要更复杂的算法（如 AEC）
        
        if reference_data is None:
            return audio_data
        
        try:
            # 将 bytes 转换为 numpy 数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            ref_array = np.frombuffer(reference_data, dtype=np.int16).astype(np.float32)
            
            # 确保长度一致
            min_len = min(len(audio_array), len(ref_array))
            audio_array = audio_array[:min_len]
            ref_array = ref_array[:min_len]
            
            # 简单的减法（实际应用中需要更复杂的算法）
            # 这里只是一个占位实现
            echo_removed = audio_array - 0.3 * ref_array
            
            # 限幅
            echo_removed = np.clip(echo_removed, -32768, 32767)
            
            logger.debug("回声消除完成")
            return echo_removed.astype(np.int16).tobytes()
        
        except Exception as e:
            logger.error(f"回声消除失败: {e}")
            return audio_data
    
    def enhance(
        self,
        audio_data: bytes,
        noise_profile: Optional[bytes] = None,
        reference_data: Optional[bytes] = None
    ) -> bytes:
        """综合音频增强
        
        Args:
            audio_data: 音频数据
            noise_profile: 噪音配置文件
            reference_data: 参考信号（用于回声消除）
            
        Returns:
            增强后的音频数据
        """
        # 1. 噪音抑制
        audio_data = self.reduce_noise(audio_data, noise_profile)
        
        # 2. 回声消除
        if reference_data:
            audio_data = self.remove_echo(audio_data, reference_data)
        
        # 3. 自动增益控制
        audio_data = self.apply_agc(audio_data)
        
        logger.debug("音频增强完成")
        return audio_data
    
    def assess_quality(self, audio_data: bytes) -> dict:
        """评估音频质量
        
        Args:
            audio_data: 音频数据
            
        Returns:
            质量指标字典，包含：
            - snr: 信噪比（dB）
            - rms: RMS 电平
            - peak: 峰值电平
            - clipping: 削波百分比
        """
        try:
            # 将 bytes 转换为 numpy 数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            audio_array = audio_array / 32768.0
            
            # 计算 RMS
            rms = np.sqrt(np.mean(audio_array ** 2))
            
            # 计算峰值
            peak = np.max(np.abs(audio_array))
            
            # 计算削波百分比
            clipping = np.sum(np.abs(audio_array) > 0.99) / len(audio_array) * 100
            
            # 估算信噪比（简单方法）
            # 假设最低 10% 的能量是噪音
            sorted_energy = np.sort(audio_array ** 2)
            noise_energy = np.mean(sorted_energy[:len(sorted_energy) // 10])
            signal_energy = np.mean(audio_array ** 2)
            
            if noise_energy > 0:
                snr = 10 * np.log10(signal_energy / noise_energy)
            else:
                snr = float('inf')
            
            quality = {
                'snr': float(snr),
                'rms': float(rms),
                'peak': float(peak),
                'clipping': float(clipping)
            }
            
            logger.debug(f"音频质量: SNR={snr:.1f}dB, RMS={rms:.3f}, Peak={peak:.3f}")
            return quality
        
        except Exception as e:
            logger.error(f"质量评估失败: {e}")
            return {
                'snr': 0.0,
                'rms': 0.0,
                'peak': 0.0,
                'clipping': 0.0
            }
