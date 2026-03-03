"""语音系统基础演示

演示音频管理、VAD 和音频质量增强的基本功能。

注意：此示例需要安装以下依赖：
    pip install pyaudio numpy scipy
    
可选依赖（用于增强功能）：
    pip install webrtcvad noisereduce
"""

import asyncio
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def demo_audio_devices():
    """演示音频设备检测"""
    print("\n" + "=" * 60)
    print("1. 音频设备检测演示")
    print("=" * 60)
    
    try:
        from aios.voice.utils import AudioManager
        
        manager = AudioManager()
        
        # 列出输入设备
        print("\n输入设备（麦克风）:")
        input_devices = manager.list_input_devices()
        for device in input_devices:
            print(f"  [{device['index']}] {device['name']}")
            print(f"      声道: {device['channels']}, 采样率: {device['sample_rate']}Hz")
        
        # 列出输出设备
        print("\n输出设备（扬声器）:")
        output_devices = manager.list_output_devices()
        for device in output_devices:
            print(f"  [{device['index']}] {device['name']}")
            print(f"      声道: {device['channels']}, 采样率: {device['sample_rate']}Hz")
        
        print(f"\n✅ 找到 {len(input_devices)} 个输入设备和 {len(output_devices)} 个输出设备")
    
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请安装: pip install pyaudio")
    except Exception as e:
        print(f"❌ 错误: {e}")


async def demo_vad():
    """演示语音活动检测"""
    print("\n" + "=" * 60)
    print("2. 语音活动检测（VAD）演示")
    print("=" * 60)
    
    try:
        from aios.voice.utils import VAD, SimpleVAD
        import numpy as np
        
        # 创建 VAD 实例
        print("\n尝试使用 WebRTC VAD...")
        vad = VAD(sample_rate=16000, aggressiveness=2)
        
        # 生成测试音频（模拟语音和静音）
        sample_rate = 16000
        duration_ms = 30
        frame_size = int(sample_rate * duration_ms / 1000)
        
        # 生成语音帧（随机噪音，较高能量）
        speech_frame = (np.random.randn(frame_size) * 5000).astype(np.int16).tobytes()
        
        # 生成静音帧（低能量）
        silence_frame = (np.random.randn(frame_size) * 100).astype(np.int16).tobytes()
        
        # 测试检测
        print("\n测试语音检测:")
        print(f"  语音帧: {vad.is_speech(speech_frame)}")
        print(f"  静音帧: {vad.is_speech(silence_frame)}")
        
        # 测试简单 VAD
        print("\n使用简单 VAD（不依赖外部库）:")
        simple_vad = SimpleVAD(sample_rate=16000)
        print(f"  语音帧: {simple_vad.is_speech(speech_frame)}")
        print(f"  静音帧: {simple_vad.is_speech(silence_frame)}")
        
        print("\n✅ VAD 演示完成")
    
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请安装: pip install numpy")
    except Exception as e:
        print(f"❌ 错误: {e}")


async def demo_audio_quality():
    """演示音频质量增强"""
    print("\n" + "=" * 60)
    print("3. 音频质量增强演示")
    print("=" * 60)
    
    try:
        from aios.voice.utils import AudioQualityEnhancer
        import numpy as np
        
        # 创建增强器
        enhancer = AudioQualityEnhancer(
            sample_rate=16000,
            enable_noise_reduction=True,
            enable_agc=True
        )
        
        # 生成测试音频（模拟带噪音的语音）
        sample_rate = 16000
        duration = 1.0  # 1 秒
        samples = int(sample_rate * duration)
        
        # 生成信号（正弦波 + 噪音）
        t = np.linspace(0, duration, samples)
        signal = np.sin(2 * np.pi * 440 * t) * 0.3  # 440Hz 正弦波
        noise = np.random.randn(samples) * 0.1  # 噪音
        audio = (signal + noise) * 32768.0
        audio_data = audio.astype(np.int16).tobytes()
        
        # 评估原始音频质量
        print("\n原始音频质量:")
        quality_before = enhancer.assess_quality(audio_data)
        print(f"  信噪比: {quality_before['snr']:.1f} dB")
        print(f"  RMS 电平: {quality_before['rms']:.3f}")
        print(f"  峰值电平: {quality_before['peak']:.3f}")
        print(f"  削波: {quality_before['clipping']:.2f}%")
        
        # 应用增强
        print("\n应用音频增强...")
        enhanced_data = enhancer.enhance(audio_data)
        
        # 评估增强后的质量
        print("\n增强后音频质量:")
        quality_after = enhancer.assess_quality(enhanced_data)
        print(f"  信噪比: {quality_after['snr']:.1f} dB")
        print(f"  RMS 电平: {quality_after['rms']:.3f}")
        print(f"  峰值电平: {quality_after['peak']:.3f}")
        print(f"  削波: {quality_after['clipping']:.2f}%")
        
        print("\n✅ 音频质量增强演示完成")
    
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请安装: pip install numpy")
    except Exception as e:
        print(f"❌ 错误: {e}")


async def main():
    """主函数"""
    print("=" * 60)
    print("AIOS 语音系统基础演示")
    print("=" * 60)
    print("\n注意：某些功能需要安装额外的依赖包")
    print("基础依赖: pip install pyaudio numpy scipy")
    print("可选依赖: pip install webrtcvad noisereduce")
    
    # 运行演示
    await demo_audio_devices()
    await demo_vad()
    await demo_audio_quality()
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    print("\n下一步:")
    print("  - 阶段 2: 实现 STT 引擎集成")
    print("  - 阶段 3: 实现 TTS 引擎集成")
    print("  - 阶段 4: 实现唤醒词检测")
    print("  - 阶段 5: 实现语音助手核心")


if __name__ == "__main__":
    asyncio.run(main())
