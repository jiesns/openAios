"""
完整语音助手演示

展示如何使用 VoiceAssistant 构建完整的语音交互应用。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from aios.voice import STTManager, TTSManager
from aios.voice.assistant import VoiceAssistant, VoiceSession
from aios.voice.engines.stt import WhisperSTTEngine
from aios.voice.engines.tts import NativeTTSEngine
from aios.voice.wake_word import SimpleWakeWordDetector


async def demo_basic_assistant():
    """演示基础语音助手"""
    print("\n" + "="*60)
    print("演示 1: 基础语音助手")
    print("="*60)
    
    try:
        # 创建 STT 管理器
        stt = STTManager(engine="whisper", language="zh-CN")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        
        # 创建 TTS 管理器
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        # 创建语音助手
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=True,
            command_timeout=5.0
        )
        
        # 初始化
        await assistant.initialize()
        print("✓ 语音助手初始化成功")
        print(f"  - STT 引擎: Whisper (tiny)")
        print(f"  - TTS 引擎: 原生")
        print(f"  - 唤醒词: hey aios, 小爱")
        print(f"  - 指令超时: 5 秒")
        
        # 启动助手
        print("\n启动语音助手...")
        print("提示: 说 'hey aios' 或 '小爱' 唤醒助手")
        print("      然后说出您的指令")
        print("      按 Ctrl+C 停止")
        
        # 启动
        start_task = asyncio.create_task(assistant.start())
        
        try:
            await start_task
        except KeyboardInterrupt:
            print("\n\n用户中断")
        
        # 停止
        await assistant.stop()
        await assistant.cleanup()
        
        print("\n✓ 基础语音助手演示完成")
        
    except Exception as e:
        print(f"\n✗ 基础语音助手演示失败: {e}")


async def demo_custom_handler():
    """演示自定义指令处理器"""
    print("\n" + "="*60)
    print("演示 2: 自定义指令处理器")
    print("="*60)
    
    try:
        # 创建组件
        stt = STTManager(engine="whisper", language="zh-CN")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=True
        )
        
        # 定义自定义指令处理器
        def custom_handler(user_input: str, session: VoiceSession) -> str:
            """自定义指令处理器"""
            user_input_lower = user_input.lower()
            
            # 计算器功能
            if "加" in user_input or "+" in user_input:
                # 简单的加法识别
                try:
                    # 提取数字
                    import re
                    numbers = re.findall(r'\d+', user_input)
                    if len(numbers) >= 2:
                        result = int(numbers[0]) + int(numbers[1])
                        return f"{numbers[0]} 加 {numbers[1]} 等于 {result}"
                except (ValueError, IndexError) as e:
                    logger.debug(f"解析数字失败: {e}")
                    pass
                except Exception as e:
                    logger.warning(f"计算时出错: {e}")
                    pass
            
            # 倒计时功能
            elif "倒计时" in user_input:
                return "好的，开始倒计时。3、2、1，时间到！"
            
            # 笑话功能
            elif "笑话" in user_input or "讲个笑话" in user_input:
                return "为什么程序员总是分不清万圣节和圣诞节？因为 Oct 31 等于 Dec 25！"
            
            # 默认响应
            else:
                return f"您说：{user_input}。这是一个自定义处理器的响应。"
        
        # 设置处理器
        assistant.set_command_handler(custom_handler)
        
        # 初始化和启动
        await assistant.initialize()
        print("✓ 语音助手初始化成功（自定义处理器）")
        print("\n支持的指令:")
        print("  - 加法: '3 加 5'")
        print("  - 倒计时: '开始倒计时'")
        print("  - 笑话: '讲个笑话'")
        
        print("\n启动语音助手...")
        print("按 Ctrl+C 停止")
        
        start_task = asyncio.create_task(assistant.start())
        
        try:
            await start_task
        except KeyboardInterrupt:
            print("\n\n用户中断")
        
        await assistant.stop()
        await assistant.cleanup()
        
        print("\n✓ 自定义指令处理器演示完成")
        
    except Exception as e:
        print(f"\n✗ 自定义指令处理器演示失败: {e}")


async def demo_direct_interaction():
    """演示直接交互（无唤醒词）"""
    print("\n" + "="*60)
    print("演示 3: 直接交互（无唤醒词）")
    print("="*60)
    
    try:
        # 创建组件
        stt = STTManager(engine="whisper", language="zh-CN")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=False  # 不使用唤醒词
        )
        
        await assistant.initialize()
        print("✓ 语音助手初始化成功（直接交互模式）")
        
        # 直接说话
        print("\n演示直接说话:")
        await assistant.speak("你好，我是语音助手")
        
        # 直接监听
        print("\n演示直接监听:")
        print("请说话（5 秒内）...")
        
        text = await assistant.listen_once(timeout=5.0)
        
        if text:
            print(f"识别结果: {text}")
            await assistant.speak(f"您说的是：{text}")
        else:
            print("未识别到语音")
        
        await assistant.cleanup()
        
        print("\n✓ 直接交互演示完成")
        
    except Exception as e:
        print(f"\n✗ 直接交互演示失败: {e}")


async def demo_session_history():
    """演示会话历史"""
    print("\n" + "="*60)
    print("演示 4: 会话历史")
    print("="*60)
    
    try:
        # 创建组件
        stt = STTManager(engine="whisper", language="zh-CN")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=False,
            context_window=5  # 保留最近 5 个会话
        )
        
        await assistant.initialize()
        print("✓ 语音助手初始化成功")
        
        # 模拟几次交互
        print("\n模拟交互:")
        
        interactions = [
            "你好",
            "现在几点",
            "今天是几号",
            "再见"
        ]
        
        for i, text in enumerate(interactions, 1):
            print(f"\n{i}. 用户: {text}")
            await assistant.speak(f"收到指令：{text}")
        
        # 查看会话历史
        print("\n会话历史:")
        history = assistant.get_session_history()
        
        if history:
            for i, session in enumerate(history, 1):
                print(f"\n会话 {i}:")
                print(f"  - 会话 ID: {session.session_id}")
                print(f"  - 时间: {session.start_time}")
                print(f"  - 唤醒词: {session.wake_word}")
                print(f"  - 用户输入: {session.user_input}")
                print(f"  - 助手响应: {session.assistant_response}")
        else:
            print("  (无会话历史)")
        
        # 清空历史
        assistant.clear_session_history()
        print("\n会话历史已清空")
        
        await assistant.cleanup()
        
        print("\n✓ 会话历史演示完成")
        
    except Exception as e:
        print(f"\n✗ 会话历史演示失败: {e}")


async def demo_state_machine():
    """演示状态机"""
    print("\n" + "="*60)
    print("演示 5: 状态机")
    print("="*60)
    
    try:
        from aios.voice.assistant import AssistantState
        
        # 创建组件
        stt = STTManager(engine="whisper", language="zh-CN")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=False
        )
        
        await assistant.initialize()
        print("✓ 语音助手初始化成功")
        
        # 显示状态转换
        print("\n状态转换演示:")
        
        states = [
            (AssistantState.IDLE, "空闲"),
            (AssistantState.LISTENING_WAKE, "监听唤醒词"),
            (AssistantState.LISTENING_COMMAND, "监听指令"),
            (AssistantState.PROCESSING, "处理中"),
            (AssistantState.SPEAKING, "说话中"),
        ]
        
        for state, desc in states:
            print(f"  - {state.value}: {desc}")
        
        print(f"\n当前状态: {assistant.state.value}")
        
        # 模拟状态转换
        print("\n模拟状态转换:")
        print(f"1. 初始状态: {assistant.state.value}")
        
        await assistant.speak("测试")
        print(f"2. 说话后: {assistant.state.value}")
        
        await assistant.cleanup()
        
        print("\n✓ 状态机演示完成")
        
    except Exception as e:
        print(f"\n✗ 状态机演示失败: {e}")


async def main():
    """主函数"""
    print("="*60)
    print("AIOS 完整语音助手演示")
    print("="*60)
    print("\n本演示展示:")
    print("  1. 基础语音助手（唤醒词 + STT + TTS）")
    print("  2. 自定义指令处理器")
    print("  3. 直接交互（无唤醒词）")
    print("  4. 会话历史")
    print("  5. 状态机")
    
    print("\n选择演示:")
    print("  1 - 基础语音助手")
    print("  2 - 自定义指令处理器")
    print("  3 - 直接交互")
    print("  4 - 会话历史")
    print("  5 - 状态机")
    print("  6 - 运行所有演示")
    
    try:
        choice = input("\n请选择 (1-6): ").strip()
        
        if choice == "1":
            await demo_basic_assistant()
        elif choice == "2":
            await demo_custom_handler()
        elif choice == "3":
            await demo_direct_interaction()
        elif choice == "4":
            await demo_session_history()
        elif choice == "5":
            await demo_state_machine()
        elif choice == "6":
            # 运行非交互式演示
            await demo_direct_interaction()
            await demo_session_history()
            await demo_state_machine()
            print("\n提示: 交互式演示（1、2）需要单独运行")
        else:
            print("无效选择")
            return
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    print("\n下一步:")
    print("  1. 集成到实际应用")
    print("  2. 自定义指令处理器")
    print("  3. 连接到 AIOS 代理系统")
    print("  4. 添加更多功能")
    print("\n详细文档: aios-v2/src/aios/voice/README.md")


if __name__ == "__main__":
    asyncio.run(main())
