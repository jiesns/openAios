"""
配置管理演示

展示如何使用配置管理器。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from aios.voice.config import ConfigManager, VoiceConfig


def demo_load_config():
    """演示加载配置"""
    print("\n" + "="*60)
    print("演示 1: 加载配置")
    print("="*60)
    
    try:
        # 创建配置管理器
        manager = ConfigManager()
        
        # 加载配置
        config = manager.load()
        
        print("✓ 配置加载成功")
        print(f"\nSTT 配置:")
        print(f"  - 引擎: {config.stt.engine}")
        print(f"  - 语言: {config.stt.language}")
        print(f"  - 模型: {config.stt.model_size}")
        
        print(f"\nTTS 配置:")
        print(f"  - 引擎: {config.tts.engine}")
        print(f"  - 语速: {config.tts.rate}")
        print(f"  - 音调: {config.tts.pitch}")
        print(f"  - 音量: {config.tts.volume}")
        
        print(f"\n唤醒词配置:")
        print(f"  - 启用: {config.wake_word.enabled}")
        print(f"  - 检测器: {config.wake_word.detector_type}")
        print(f"  - 唤醒词: {', '.join(config.wake_word.wake_words)}")
        print(f"  - 灵敏度: {config.wake_word.sensitivity}")
        
        print(f"\n助手配置:")
        print(f"  - 指令超时: {config.assistant.command_timeout} 秒")
        print(f"  - 上下文窗口: {config.assistant.context_window}")
        print(f"  - 自动启动: {config.assistant.auto_start}")
        print(f"  - 离线模式: {config.assistant.offline_mode}")
        
        print(f"\n音频配置:")
        print(f"  - 采样率: {config.audio.sample_rate} Hz")
        print(f"  - 块大小: {config.audio.chunk_size}")
        print(f"  - 通道数: {config.audio.channels}")
        
        print("\n✓ 加载配置演示完成")
        
    except Exception as e:
        print(f"\n✗ 加载配置演示失败: {e}")


def demo_save_config():
    """演示保存配置"""
    print("\n" + "="*60)
    print("演示 2: 保存配置")
    print("="*60)
    
    try:
        # 创建配置
        config = VoiceConfig()
        
        # 修改配置
        config.stt.engine = "whisper"
        config.stt.model_size = "small"
        config.tts.engine = "azure"
        config.tts.rate = 1.2
        config.wake_word.wake_words = ["hey aios", "小爱", "你好"]
        
        print("配置已修改:")
        print(f"  - STT 引擎: {config.stt.engine}")
        print(f"  - STT 模型: {config.stt.model_size}")
        print(f"  - TTS 引擎: {config.tts.engine}")
        print(f"  - TTS 语速: {config.tts.rate}")
        print(f"  - 唤醒词: {', '.join(config.wake_word.wake_words)}")
        
        # 保存配置
        manager = ConfigManager()
        manager._config = config
        
        save_path = Path("voice_test.yaml")
        success = manager.save(save_path)
        
        if success:
            print(f"\n✓ 配置已保存到 {save_path}")
            
            # 读取并显示
            print("\n保存的配置内容:")
            with open(save_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content[:500] + "..." if len(content) > 500 else content)
            
            # 清理
            save_path.unlink()
            print(f"\n✓ 测试文件已删除")
        else:
            print("\n✗ 保存配置失败")
        
        print("\n✓ 保存配置演示完成")
        
    except Exception as e:
        print(f"\n✗ 保存配置演示失败: {e}")


def demo_validate_config():
    """演示配置验证"""
    print("\n" + "="*60)
    print("演示 3: 配置验证")
    print("="*60)
    
    try:
        print("\n测试 1: 有效配置")
        config1 = VoiceConfig()
        is_valid = config1.validate()
        print(f"  结果: {'✓ 有效' if is_valid else '✗ 无效'}")
        
        print("\n测试 2: 无效的 STT 引擎")
        config2 = VoiceConfig()
        config2.stt.engine = "invalid_engine"
        is_valid = config2.validate()
        print(f"  结果: {'✓ 有效' if is_valid else '✗ 无效（预期）'}")
        
        print("\n测试 3: 无效的语速")
        config3 = VoiceConfig()
        config3.tts.rate = 10.0  # 超出范围
        is_valid = config3.validate()
        print(f"  结果: {'✓ 有效' if is_valid else '✗ 无效（预期）'}")
        
        print("\n测试 4: 无效的灵敏度")
        config4 = VoiceConfig()
        config4.wake_word.sensitivity = 2.0  # 超出范围
        is_valid = config4.validate()
        print(f"  结果: {'✓ 有效' if is_valid else '✗ 无效（预期）'}")
        
        print("\n✓ 配置验证演示完成")
        
    except Exception as e:
        print(f"\n✗ 配置验证演示失败: {e}")


def demo_env_override():
    """演示环境变量覆盖"""
    print("\n" + "="*60)
    print("演示 4: 环境变量覆盖")
    print("="*60)
    
    try:
        import os
        
        # 设置环境变量
        os.environ["AIOS_STT_ENGINE"] = "azure"
        os.environ["AIOS_STT_LANGUAGE"] = "en-US"
        os.environ["AIOS_TTS_ENGINE"] = "google"
        
        print("设置环境变量:")
        print("  - AIOS_STT_ENGINE=azure")
        print("  - AIOS_STT_LANGUAGE=en-US")
        print("  - AIOS_TTS_ENGINE=google")
        
        # 加载配置
        manager = ConfigManager()
        config = manager.load()
        
        print("\n加载后的配置:")
        print(f"  - STT 引擎: {config.stt.engine}")
        print(f"  - STT 语言: {config.stt.language}")
        print(f"  - TTS 引擎: {config.tts.engine}")
        
        # 清理环境变量
        del os.environ["AIOS_STT_ENGINE"]
        del os.environ["AIOS_STT_LANGUAGE"]
        del os.environ["AIOS_TTS_ENGINE"]
        
        print("\n✓ 环境变量覆盖演示完成")
        
    except Exception as e:
        print(f"\n✗ 环境变量覆盖演示失败: {e}")


def demo_create_default():
    """演示创建默认配置"""
    print("\n" + "="*60)
    print("演示 5: 创建默认配置文件")
    print("="*60)
    
    try:
        # 创建默认配置
        config_path = Path("voice_default.yaml")
        success = ConfigManager.create_default_config(config_path)
        
        if success:
            print(f"✓ 默认配置已创建: {config_path}")
            
            # 显示内容
            print("\n配置文件内容:")
            with open(config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content[:800] + "..." if len(content) > 800 else content)
            
            # 清理
            config_path.unlink()
            print(f"\n✓ 测试文件已删除")
        else:
            print("✗ 创建默认配置失败")
        
        print("\n✓ 创建默认配置演示完成")
        
    except Exception as e:
        print(f"\n✗ 创建默认配置演示失败: {e}")


async def demo_with_assistant():
    """演示配置与语音助手集成"""
    print("\n" + "="*60)
    print("演示 6: 配置与语音助手集成")
    print("="*60)
    
    try:
        from aios.voice import VoiceAssistant, STTManager, TTSManager
        from aios.voice.engines.stt import WhisperSTTEngine
        from aios.voice.engines.tts import NativeTTSEngine
        
        # 加载配置
        manager = ConfigManager()
        config = manager.load()
        
        print("从配置创建语音助手:")
        print(f"  - STT 引擎: {config.stt.engine}")
        print(f"  - TTS 引擎: {config.tts.engine}")
        print(f"  - 唤醒词: {', '.join(config.wake_word.wake_words)}")
        
        # 创建 STT 管理器
        stt = STTManager(
            engine=config.stt.engine,
            language=config.stt.language
        )
        
        if config.stt.engine == "whisper":
            stt.register_engine("whisper", WhisperSTTEngine(
                model_size=config.stt.model_size
            ))
        
        # 创建 TTS 管理器
        tts = TTSManager(engine=config.tts.engine)
        
        if config.tts.engine == "native":
            tts.register_engine("native", NativeTTSEngine())
        
        # 创建助手
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=config.wake_word.detector_type == "simple",
            command_timeout=config.assistant.command_timeout,
            context_window=config.assistant.context_window
        )
        
        print("\n✓ 语音助手创建成功")
        print(f"  - 指令超时: {config.assistant.command_timeout} 秒")
        print(f"  - 上下文窗口: {config.assistant.context_window}")
        
        # 清理
        await assistant.cleanup()
        
        print("\n✓ 配置与语音助手集成演示完成")
        
    except Exception as e:
        print(f"\n✗ 配置与语音助手集成演示失败: {e}")


def main():
    """主函数"""
    print("="*60)
    print("AIOS 配置管理演示")
    print("="*60)
    print("\n本演示展示:")
    print("  1. 加载配置")
    print("  2. 保存配置")
    print("  3. 配置验证")
    print("  4. 环境变量覆盖")
    print("  5. 创建默认配置文件")
    print("  6. 配置与语音助手集成")
    
    try:
        # 运行所有演示
        demo_load_config()
        demo_save_config()
        demo_validate_config()
        demo_env_override()
        demo_create_default()
        asyncio.run(demo_with_assistant())
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
    
    print("\n" + "="*60)
    print("演示完成！")
    print("="*60)
    print("\n下一步:")
    print("  1. 复制 config/voice.example.yaml 为 voice.yaml")
    print("  2. 根据需要修改配置")
    print("  3. 使用配置创建语音助手")
    print("\n配置文件位置:")
    print("  - ~/.aios/voice.yaml (用户配置)")
    print("  - ./config/voice.yaml (项目配置)")
    print("  - ./voice.yaml (当前目录)")


if __name__ == "__main__":
    main()
