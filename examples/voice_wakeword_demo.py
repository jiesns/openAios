"""
唤醒词检测演示

展示如何使用唤醒词检测器。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from aios.voice.wake_word import WakeWordDetector, SimpleWakeWordDetector


async def demo_simple_detector():
    """演示简单唤醒词检测器"""
    print("\n" + "="*60)
    print("演示 1: 简单唤醒词检测器")
    print("="*60)
    
    try:
        # 创建检测器
        detector = SimpleWakeWordDetector(
            wake_words=["hey aios", "小爱"],
            check_interval=2.0
        )
        
        # 初始化
        await detector.initialize()
        print("✓ 简单唤醒词检测器初始化成功")
        print(f"  - 唤醒词: {', '.join(detector.wake_words)}")
        print(f"  - 检查间隔: {detector.check_interval} 秒")
        
        # 定义回调函数
        def on_wake_word_detected(wake_word: str):
            print(f"\n🎤 检测到唤醒词: {wake_word}")
            print("   (在实际应用中，这里会启动语音助手)")
        
        # 开始监听
        print("\n开始监听...")
        print("提示: 请说出唤醒词（如 'hey aios' 或 '小爱'）")
        print("      按 Ctrl+C 停止")
        
        # 在后台任务中监听
        listen_task = asyncio.create_task(
            detector.start_listening(on_wake_word_detected)
        )
        
        # 等待用户中断
        try:
            await listen_task
        except KeyboardInterrupt:
            print("\n\n用户中断")
        
        # 停止监听
        await detector.stop_listening()
        await detector.cleanup()
        
        print("\n✓ 简单唤醒词检测器演示完成")
        
    except Exception as e:
        print(f"\n✗ 简单唤醒词检测器演示失败: {e}")


async def demo_porcupine_detector():
    """演示 Porcupine 唤醒词检测器"""
    print("\n" + "="*60)
    print("演示 2: Porcupine 唤醒词检测器")
    print("="*60)
    
    try:
        # 检查是否有 Picovoice Access Key
        import os
        access_key = os.getenv("PICOVOICE_ACCESS_KEY")
        
        if not access_key:
            print("⚠ 未设置 PICOVOICE_ACCESS_KEY 环境变量")
            print("  请访问 https://console.picovoice.ai/ 获取 Access Key")
            print("  然后设置环境变量: export PICOVOICE_ACCESS_KEY=your_key")
            print("\n跳过 Porcupine 演示")
            return
        
        # 创建检测器
        detector = WakeWordDetector(
            wake_words=["hey siri", "alexa"],  # Porcupine 内置唤醒词
            sensitivity=0.5
        )
        
        # 初始化
        await detector.initialize()
        print("✓ Porcupine 唤醒词检测器初始化成功")
        print(f"  - 唤醒词: {', '.join(detector.wake_words)}")
        print(f"  - 灵敏度: {detector.sensitivity}")
        
        # 定义回调函数
        def on_wake_word_detected(wake_word: str):
            print(f"\n🎤 检测到唤醒词: {wake_word}")
            print("   (Porcupine 检测，低延迟)")
        
        # 开始监听
        print("\n开始监听...")
        print("提示: 请说出唤醒词")
        print("      按 Ctrl+C 停止")
        
        # 在后台任务中监听
        listen_task = asyncio.create_task(
            detector.start_listening(on_wake_word_detected)
        )
        
        # 等待用户中断
        try:
            await listen_task
        except KeyboardInterrupt:
            print("\n\n用户中断")
        
        # 停止监听
        await detector.stop_listening()
        await detector.cleanup()
        
        print("\n✓ Porcupine 唤醒词检测器演示完成")
        
    except Exception as e:
        print(f"\n✗ Porcupine 唤醒词检测器演示失败: {e}")


async def demo_with_voice_assistant():
    """演示唤醒词 + 语音助手"""
    print("\n" + "="*60)
    print("演示 3: 唤醒词 + 语音助手（模拟）")
    print("="*60)
    
    try:
        from aios.voice import STTManager, TTSManager
        from aios.voice.engines.stt import WhisperSTTEngine
        from aios.voice.engines.tts import NativeTTSEngine
        
        # 创建唤醒词检测器
        wake_detector = SimpleWakeWordDetector(
            wake_words=["hey aios"],
            check_interval=2.0
        )
        await wake_detector.initialize()
        
        # 创建 STT 和 TTS
        stt = STTManager(engine="whisper")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        await stt.initialize()
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        await tts.initialize()
        
        print("✓ 语音助手组件初始化成功")
        print("  - 唤醒词检测器: 简单检测器")
        print("  - STT 引擎: Whisper (tiny)")
        print("  - TTS 引擎: 原生")
        
        # 定义唤醒词回调
        async def on_wake_word(wake_word: str):
            print(f"\n🎤 检测到唤醒词: {wake_word}")
            print("   启动语音助手...")
            
            # 播放确认音
            await tts.speak("我在听")
            
            # 录制用户指令（模拟）
            print("   请说出您的指令...")
            # 在实际应用中，这里会录制音频并识别
            
            print("   (演示模式，跳过实际录制)")
        
        # 开始监听
        print("\n开始监听唤醒词...")
        print("提示: 请说 'hey aios' 唤醒助手")
        print("      按 Ctrl+C 停止")
        
        # 包装回调为同步函数
        def sync_callback(wake_word: str):
            asyncio.create_task(on_wake_word(wake_word))
        
        listen_task = asyncio.create_task(
            wake_detector.start_listening(sync_callback)
        )
        
        try:
            await listen_task
        except KeyboardInterrupt:
            print("\n\n用户中断")
        
        # 清理
        await wake_detector.cleanup()
        await stt.cleanup()
        await tts.cleanup()
        
        print("\n✓ 语音助手演示完成")
        
    except Exception as e:
        print(f"\n✗ 语音助手演示失败: {e}")


async def demo_sensitivity_test():
    """演示灵敏度测试"""
    print("\n" + "="*60)
    print("演示 4: 灵敏度测试")
    print("="*60)
    
    try:
        print("\n测试不同灵敏度设置:")
        
        sensitivities = [0.3, 0.5, 0.7]
        
        for sensitivity in sensitivities:
            print(f"\n灵敏度: {sensitivity}")
            
            detector = WakeWordDetector(
                wake_words=["hey aios"],
                sensitivity=sensitivity
            )
            
            await detector.initialize()
            print(f"  ✓ 检测器初始化成功")
            
            await detector.cleanup()
        
        print("\n提示:")
        print("  - 低灵敏度 (0.3): 减少误触发，但可能漏检")
        print("  - 中灵敏度 (0.5): 平衡准确性和响应性")
        print("  - 高灵敏度 (0.7): 更容易触发，但可能误触发")
        
        print("\n✓ 灵敏度测试完成")
        
    except Exception as e:
        print(f"\n✗ 灵敏度测试失败: {e}")


async def main():
    """主函数"""
    print("="*60)
    print("AIOS 唤醒词检测完整演示")
    print("="*60)
    print("\n本演示展示:")
    print("  1. 简单唤醒词检测器（基于 STT）")
    print("  2. Porcupine 唤醒词检测器（专业方案）")
    print("  3. 唤醒词 + 语音助手（模拟）")
    print("  4. 灵敏度测试")
    
    print("\n选择演示:")
    print("  1 - 简单唤醒词检测器")
    print("  2 - Porcupine 唤醒词检测器")
    print("  3 - 唤醒词 + 语音助手")
    print("  4 - 灵敏度测试")
    print("  5 - 运行所有演示")
    
    try:
        choice = input("\n请选择 (1-5): ").strip()
        
        if choice == "1":
            await demo_simple_detector()
        elif choice == "2":
            await demo_porcupine_detector()
        elif choice == "3":
            await demo_with_voice_assistant()
        elif choice == "4":
            await demo_sensitivity_test()
        elif choice == "5":
            await demo_simple_detector()
            await demo_porcupine_detector()
            await demo_with_voice_assistant()
            await demo_sensitivity_test()
        else:
            print("无效选择")
            return
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    print("\n下一步:")
    print("  1. 安装 Porcupine（可选）:")
    print("     pip install pvporcupine")
    print("  2. 获取 Picovoice Access Key:")
    print("     https://console.picovoice.ai/")
    print("  3. 设置环境变量:")
    print("     export PICOVOICE_ACCESS_KEY=your_key")
    print("  4. 集成到实际应用")
    print("\n详细文档: aios-v2/src/aios/voice/README.md")


if __name__ == "__main__":
    asyncio.run(main())
