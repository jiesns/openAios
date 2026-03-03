"""
语音识别（STT）完整演示

展示如何使用不同的 STT 引擎进行语音识别。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from aios.voice import STTManager
from aios.voice.engines.stt import WhisperSTTEngine, AzureSTTEngine, GoogleSTTEngine
from aios.voice.utils import AudioManager


async def demo_whisper_stt():
    """演示 Whisper STT 引擎"""
    print("\n" + "="*60)
    print("演示 1: Whisper STT 引擎（本地识别）")
    print("="*60)
    
    try:
        # 创建 Whisper 引擎
        engine = WhisperSTTEngine(model_size="base")
        await engine.initialize()
        
        print(f"✓ Whisper 引擎初始化成功")
        print(f"  - 模型: {engine.model_size}")
        print(f"  - 使用 faster-whisper: {engine.use_faster}")
        
        # 模拟音频数据（实际应用中从麦克风获取）
        print("\n提示: 在实际应用中，这里会从麦克风录制音频")
        print("      当前演示使用模拟数据")
        
        # 清理
        await engine.cleanup()
        print("\n✓ Whisper 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ Whisper 引擎演示失败: {e}")


async def demo_azure_stt():
    """演示 Azure STT 引擎"""
    print("\n" + "="*60)
    print("演示 2: Azure Speech STT 引擎（云端识别）")
    print("="*60)
    
    try:
        # 注意：需要设置 Azure 凭证
        print("提示: 需要 Azure Speech 服务凭证")
        print("      请设置环境变量:")
        print("      - AZURE_SPEECH_KEY")
        print("      - AZURE_SPEECH_REGION")
        
        import os
        speech_key = os.getenv("AZURE_SPEECH_KEY")
        speech_region = os.getenv("AZURE_SPEECH_REGION")
        
        if not speech_key or not speech_region:
            print("\n⚠ 未设置 Azure 凭证，跳过演示")
            return
        
        # 创建 Azure 引擎
        engine = AzureSTTEngine(
            speech_key=speech_key,
            speech_region=speech_region
        )
        await engine.initialize()
        
        print(f"\n✓ Azure STT 引擎初始化成功")
        print(f"  - 区域: {speech_region}")
        
        # 清理
        await engine.cleanup()
        print("\n✓ Azure STT 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ Azure STT 引擎演示失败: {e}")


async def demo_google_stt():
    """演示 Google Cloud Speech STT 引擎"""
    print("\n" + "="*60)
    print("演示 3: Google Cloud Speech STT 引擎（云端识别）")
    print("="*60)
    
    try:
        # 注意：需要设置 Google Cloud 凭证
        print("提示: 需要 Google Cloud Speech 服务凭证")
        print("      请设置环境变量:")
        print("      - GOOGLE_APPLICATION_CREDENTIALS (凭证文件路径)")
        
        import os
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        if not credentials_path:
            print("\n⚠ 未设置 Google Cloud 凭证，跳过演示")
            return
        
        # 创建 Google 引擎
        engine = GoogleSTTEngine(
            credentials_path=credentials_path,
            model="default",
            use_enhanced=True
        )
        await engine.initialize()
        
        print(f"\n✓ Google STT 引擎初始化成功")
        print(f"  - 模型: {engine.model}")
        print(f"  - 增强模式: {engine.use_enhanced}")
        
        # 清理
        await engine.cleanup()
        print("\n✓ Google STT 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ Google STT 引擎演示失败: {e}")


async def demo_stt_manager():
    """演示 STT 管理器（多引擎管理）"""
    print("\n" + "="*60)
    print("演示 4: STT 管理器（多引擎管理和切换）")
    print("="*60)
    
    try:
        # 创建 STT 管理器
        manager = STTManager(engine="whisper", language="zh-CN")
        
        # 注册多个引擎
        print("\n注册 STT 引擎:")
        
        # 1. Whisper（本地）
        whisper_engine = WhisperSTTEngine(model_size="base")
        manager.register_engine("whisper", whisper_engine)
        print("  ✓ Whisper 引擎已注册")
        
        # 2. Azure（如果有凭证）
        import os
        if os.getenv("AZURE_SPEECH_KEY") and os.getenv("AZURE_SPEECH_REGION"):
            azure_engine = AzureSTTEngine(
                speech_key=os.getenv("AZURE_SPEECH_KEY"),
                speech_region=os.getenv("AZURE_SPEECH_REGION")
            )
            manager.register_engine("azure", azure_engine)
            print("  ✓ Azure 引擎已注册")
        
        # 3. Google（如果有凭证）
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            google_engine = GoogleSTTEngine(
                credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            )
            manager.register_engine("google", google_engine)
            print("  ✓ Google 引擎已注册")
        
        # 初始化管理器
        await manager.initialize()
        print(f"\n✓ STT 管理器初始化成功")
        print(f"  - 当前引擎: {manager.current_engine}")
        print(f"  - 可用引擎: {', '.join(manager.list_engines())}")
        
        # 演示引擎切换
        print("\n演示引擎切换:")
        for engine_name in manager.list_engines():
            print(f"  - 切换到 {engine_name} 引擎")
            manager.switch_engine(engine_name)
            print(f"    当前引擎: {manager.current_engine}")
        
        # 清理
        await manager.cleanup()
        print("\n✓ STT 管理器演示完成")
        
    except Exception as e:
        print(f"\n✗ STT 管理器演示失败: {e}")


async def demo_audio_devices():
    """演示音频设备管理"""
    print("\n" + "="*60)
    print("演示 5: 音频设备管理")
    print("="*60)
    
    try:
        # 创建音频管理器
        audio_manager = AudioManager()
        
        # 列出输入设备
        print("\n可用的音频输入设备:")
        input_devices = audio_manager.list_input_devices()
        for device in input_devices:
            print(f"  [{device['index']}] {device['name']}")
            print(f"      采样率: {device['default_sample_rate']} Hz")
            print(f"      通道数: {device['max_input_channels']}")
        
        # 列出输出设备
        print("\n可用的音频输出设备:")
        output_devices = audio_manager.list_output_devices()
        for device in output_devices:
            print(f"  [{device['index']}] {device['name']}")
            print(f"      采样率: {device['default_sample_rate']} Hz")
            print(f"      通道数: {device['max_output_channels']}")
        
        print("\n✓ 音频设备管理演示完成")
        
    except Exception as e:
        print(f"\n✗ 音频设备管理演示失败: {e}")


async def main():
    """主函数"""
    print("="*60)
    print("AIOS 语音识别（STT）完整演示")
    print("="*60)
    print("\n本演示展示:")
    print("  1. Whisper STT 引擎（本地识别）")
    print("  2. Azure Speech STT 引擎（云端识别）")
    print("  3. Google Cloud Speech STT 引擎（云端识别）")
    print("  4. STT 管理器（多引擎管理和切换）")
    print("  5. 音频设备管理")
    
    # 运行所有演示
    await demo_whisper_stt()
    await demo_azure_stt()
    await demo_google_stt()
    await demo_stt_manager()
    await demo_audio_devices()
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    print("\n下一步:")
    print("  1. 安装所需依赖:")
    print("     pip install openai-whisper faster-whisper")
    print("     pip install azure-cognitiveservices-speech")
    print("     pip install google-cloud-speech")
    print("  2. 设置云服务凭证（如需使用）")
    print("  3. 运行实际的语音识别应用")
    print("\n详细文档: aios-v2/src/aios/voice/README.md")


if __name__ == "__main__":
    asyncio.run(main())
