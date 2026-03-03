"""
语音合成（TTS）完整演示

展示如何使用不同的 TTS 引擎进行语音合成。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from aios.voice import TTSManager
from aios.voice.engines.tts import AzureTTSEngine, GoogleTTSEngine, NativeTTSEngine


async def demo_native_tts():
    """演示原生 TTS 引擎"""
    print("\n" + "="*60)
    print("演示 1: 原生 TTS 引擎（离线可用）")
    print("="*60)
    
    try:
        # 创建原生引擎
        engine = NativeTTSEngine()
        await engine.initialize()
        
        print(f"✓ 原生 TTS 引擎初始化成功")
        
        # 列出可用语音
        print("\n可用的语音:")
        voices = await engine.list_voices()
        for i, voice in enumerate(voices[:5], 1):  # 只显示前 5 个
            print(f"  {i}. {voice.name} ({voice.locale}) - {voice.gender}")
        
        if len(voices) > 5:
            print(f"  ... 还有 {len(voices) - 5} 个语音")
        
        # 合成测试
        print("\n合成测试文本...")
        result = await engine.synthesize(
            "你好，我是 AIOS 语音助手。",
            rate=200,
            volume=1.0
        )
        
        if result.error:
            print(f"✗ 合成失败: {result.error}")
        else:
            print(f"✓ 合成成功")
            print(f"  - 音频大小: {len(result.audio_data)} 字节")
            print(f"  - 采样率: {result.sample_rate} Hz")
            print(f"  - 时长: {result.duration:.2f} 秒")
        
        # 清理
        await engine.cleanup()
        print("\n✓ 原生 TTS 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ 原生 TTS 引擎演示失败: {e}")


async def demo_azure_tts():
    """演示 Azure TTS 引擎"""
    print("\n" + "="*60)
    print("演示 2: Azure Speech TTS 引擎（云端合成）")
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
        engine = AzureTTSEngine(
            speech_key=speech_key,
            speech_region=speech_region,
            default_voice="zh-CN-XiaoxiaoNeural"
        )
        await engine.initialize()
        
        print(f"\n✓ Azure TTS 引擎初始化成功")
        print(f"  - 区域: {speech_region}")
        print(f"  - 默认语音: zh-CN-XiaoxiaoNeural")
        
        # 列出中文语音
        print("\n可用的中文语音:")
        voices = await engine.list_voices(language="zh-CN")
        for i, voice in enumerate(voices[:5], 1):
            print(f"  {i}. {voice.name} ({voice.id}) - {voice.gender}")
        
        if len(voices) > 5:
            print(f"  ... 还有 {len(voices) - 5} 个语音")
        
        # 合成测试
        print("\n合成测试文本...")
        result = await engine.synthesize(
            "你好，我是晓晓。很高兴为您服务！",
            voice="zh-CN-XiaoxiaoNeural",
            rate=1.0,
            pitch=0,
            style="cheerful"
        )
        
        if result.error:
            print(f"✗ 合成失败: {result.error}")
        else:
            print(f"✓ 合成成功")
            print(f"  - 音频大小: {len(result.audio_data)} 字节")
            print(f"  - 采样率: {result.sample_rate} Hz")
            print(f"  - 时长: {result.duration:.2f} 秒")
            print(f"  - 格式: {result.metadata.get('format', 'unknown')}")
        
        # 清理
        await engine.cleanup()
        print("\n✓ Azure TTS 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ Azure TTS 引擎演示失败: {e}")


async def demo_google_tts():
    """演示 Google Cloud TTS 引擎"""
    print("\n" + "="*60)
    print("演示 3: Google Cloud TTS 引擎（云端合成）")
    print("="*60)
    
    try:
        # 注意：需要设置 Google Cloud 凭证
        print("提示: 需要 Google Cloud TTS 服务凭证")
        print("      请设置环境变量:")
        print("      - GOOGLE_APPLICATION_CREDENTIALS (凭证文件路径)")
        
        import os
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        if not credentials_path:
            print("\n⚠ 未设置 Google Cloud 凭证，跳过演示")
            return
        
        # 创建 Google 引擎
        engine = GoogleTTSEngine(
            credentials_path=credentials_path,
            default_voice="zh-CN-Standard-A"
        )
        await engine.initialize()
        
        print(f"\n✓ Google TTS 引擎初始化成功")
        print(f"  - 默认语音: zh-CN-Standard-A")
        
        # 列出中文语音
        print("\n可用的中文语音:")
        voices = await engine.list_voices(language="zh-CN")
        for i, voice in enumerate(voices, 1):
            print(f"  {i}. {voice.name} ({voice.id}) - {voice.gender}")
        
        # 合成测试
        print("\n合成测试文本...")
        result = await engine.synthesize(
            "你好，我是 Google 语音助手。",
            voice="zh-CN-Standard-A",
            rate=1.0,
            pitch=0.0
        )
        
        if result.error:
            print(f"✗ 合成失败: {result.error}")
        else:
            print(f"✓ 合成成功")
            print(f"  - 音频大小: {len(result.audio_data)} 字节")
            print(f"  - 采样率: {result.sample_rate} Hz")
            print(f"  - 时长: {result.duration:.2f} 秒")
            print(f"  - 格式: {result.metadata.get('format', 'unknown')}")
        
        # 清理
        await engine.cleanup()
        print("\n✓ Google TTS 引擎演示完成")
        
    except Exception as e:
        print(f"\n✗ Google TTS 引擎演示失败: {e}")


async def demo_tts_manager():
    """演示 TTS 管理器（多引擎管理）"""
    print("\n" + "="*60)
    print("演示 4: TTS 管理器（多引擎管理和切换）")
    print("="*60)
    
    try:
        # 创建 TTS 管理器
        manager = TTSManager(engine="native")
        
        # 注册多个引擎
        print("\n注册 TTS 引擎:")
        
        # 1. 原生（离线）
        native_engine = NativeTTSEngine()
        manager.register_engine("native", native_engine)
        print("  ✓ 原生引擎已注册")
        
        # 2. Azure（如果有凭证）
        import os
        if os.getenv("AZURE_SPEECH_KEY") and os.getenv("AZURE_SPEECH_REGION"):
            azure_engine = AzureTTSEngine(
                speech_key=os.getenv("AZURE_SPEECH_KEY"),
                speech_region=os.getenv("AZURE_SPEECH_REGION")
            )
            manager.register_engine("azure", azure_engine)
            print("  ✓ Azure 引擎已注册")
        
        # 3. Google（如果有凭证）
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            google_engine = GoogleTTSEngine(
                credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            )
            manager.register_engine("google", google_engine)
            print("  ✓ Google 引擎已注册")
        
        # 初始化管理器
        await manager.initialize()
        print(f"\n✓ TTS 管理器初始化成功")
        print(f"  - 当前引擎: {manager.current_engine}")
        print(f"  - 可用引擎: {', '.join(manager.list_engines())}")
        
        # 演示引擎切换和合成
        print("\n演示引擎切换和合成:")
        test_text = "这是一个测试。"
        
        for engine_name in manager.list_engines():
            print(f"\n  使用 {engine_name} 引擎:")
            manager.switch_engine(engine_name)
            
            result = await manager.synthesize(test_text)
            if result.error:
                print(f"    ✗ 合成失败: {result.error}")
            else:
                print(f"    ✓ 合成成功 ({len(result.audio_data)} 字节)")
        
        # 清理
        await manager.cleanup()
        print("\n✓ TTS 管理器演示完成")
        
    except Exception as e:
        print(f"\n✗ TTS 管理器演示失败: {e}")


async def demo_voice_parameters():
    """演示语音参数调整"""
    print("\n" + "="*60)
    print("演示 5: 语音参数调整（语速、音调、音量）")
    print("="*60)
    
    try:
        # 使用原生引擎演示
        engine = NativeTTSEngine()
        await engine.initialize()
        
        print("\n测试文本: '语音参数调整测试'")
        
        # 测试不同语速
        print("\n1. 语速测试:")
        for rate in [150, 200, 250]:
            print(f"   - 语速 {rate} wpm")
            result = await engine.synthesize(
                "语音参数调整测试",
                rate=rate
            )
            if not result.error:
                print(f"     ✓ 合成成功 ({len(result.audio_data)} 字节)")
        
        # 测试不同音量
        print("\n2. 音量测试:")
        for volume in [0.5, 0.75, 1.0]:
            print(f"   - 音量 {volume}")
            result = await engine.synthesize(
                "语音参数调整测试",
                volume=volume
            )
            if not result.error:
                print(f"     ✓ 合成成功 ({len(result.audio_data)} 字节)")
        
        # 清理
        await engine.cleanup()
        print("\n✓ 语音参数调整演示完成")
        
    except Exception as e:
        print(f"\n✗ 语音参数调整演示失败: {e}")


async def main():
    """主函数"""
    print("="*60)
    print("AIOS 语音合成（TTS）完整演示")
    print("="*60)
    print("\n本演示展示:")
    print("  1. 原生 TTS 引擎（离线可用）")
    print("  2. Azure Speech TTS 引擎（云端合成）")
    print("  3. Google Cloud TTS 引擎（云端合成）")
    print("  4. TTS 管理器（多引擎管理和切换）")
    print("  5. 语音参数调整（语速、音调、音量）")
    
    # 运行所有演示
    await demo_native_tts()
    await demo_azure_tts()
    await demo_google_tts()
    await demo_tts_manager()
    await demo_voice_parameters()
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    print("\n下一步:")
    print("  1. 安装所需依赖:")
    print("     pip install pyttsx3  # 原生 TTS")
    print("     pip install azure-cognitiveservices-speech  # Azure")
    print("     pip install google-cloud-texttospeech  # Google")
    print("  2. 设置云服务凭证（如需使用）")
    print("  3. 运行实际的语音合成应用")
    print("\n详细文档: aios-v2/src/aios/voice/README.md")


if __name__ == "__main__":
    asyncio.run(main())
