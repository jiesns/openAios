"""
语音交互 CLI 命令

提供命令行工具来管理和测试语音交互系统。
"""

import asyncio
import click
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


@click.group()
def voice():
    """语音交互系统命令"""
    pass


@voice.command()
@click.option('--engine', default='whisper', help='STT 引擎 (whisper/azure/google)')
@click.option('--language', default='zh-CN', help='语言代码')
@click.option('--timeout', default=5.0, help='录制超时（秒）')
def listen(engine, language, timeout):
    """监听并识别语音"""
    async def _listen():
        from aios.voice import STTManager
        from aios.voice.engines.stt import WhisperSTTEngine
        from aios.voice.utils import AudioManager
        
        click.echo(f"使用 {engine} 引擎监听...")
        
        # 创建 STT 管理器
        stt = STTManager(engine=engine, language=language)
        
        if engine == "whisper":
            stt.register_engine("whisper", WhisperSTTEngine(model_size="base"))
        
        await stt.initialize()
        
        # 录制音频
        click.echo(f"请说话（{timeout} 秒内）...")
        audio_manager = AudioManager(sample_rate=16000)
        
        audio_data = bytearray()
        chunks = int(timeout * 16000 / 1024)
        
        async for chunk in audio_manager.record_stream():
            audio_data.extend(chunk)
            chunks -= 1
            if chunks <= 0:
                break
        
        # 识别
        click.echo("正在识别...")
        result = await stt.transcribe(bytes(audio_data))
        
        if result.error:
            click.echo(f"错误: {result.error}", err=True)
        else:
            click.echo(f"\n识别结果: {result.text}")
            click.echo(f"置信度: {result.confidence:.2f}")
        
        await stt.cleanup()
    
    asyncio.run(_listen())


@voice.command()
@click.argument('text')
@click.option('--engine', default='native', help='TTS 引擎 (native/azure/google)')
@click.option('--voice', default=None, help='语音 ID')
@click.option('--rate', default=1.0, help='语速')
def speak(text, engine, voice, rate):
    """将文本转换为语音"""
    async def _speak():
        from aios.voice import TTSManager
        from aios.voice.engines.tts import NativeTTSEngine
        
        click.echo(f"使用 {engine} 引擎合成...")
        
        # 创建 TTS 管理器
        tts = TTSManager(engine=engine)
        
        if engine == "native":
            tts.register_engine("native", NativeTTSEngine())
        
        await tts.initialize()
        
        # 合成并播放
        await tts.speak(text, voice=voice, rate=rate)
        
        click.echo("✓ 播放完成")
        
        await tts.cleanup()
    
    asyncio.run(_speak())


@voice.command()
def devices():
    """列出音频设备"""
    from aios.voice.utils import AudioManager
    
    audio_manager = AudioManager()
    
    click.echo("\n输入设备:")
    input_devices = audio_manager.list_input_devices()
    for device in input_devices:
        click.echo(f"  [{device['index']}] {device['name']}")
        click.echo(f"      采样率: {device['default_sample_rate']} Hz")
        click.echo(f"      通道数: {device['max_input_channels']}")
    
    click.echo("\n输出设备:")
    output_devices = audio_manager.list_output_devices()
    for device in output_devices:
        click.echo(f"  [{device['index']}] {device['name']}")
        click.echo(f"      采样率: {device['default_sample_rate']} Hz")
        click.echo(f"      通道数: {device['max_output_channels']}")


@voice.command()
@click.option('--path', default=None, help='配置文件路径')
def config(path):
    """显示或创建配置文件"""
    from aios.voice.config import ConfigManager
    from pathlib import Path as PathLib
    
    if path:
        config_path = PathLib(path)
        
        if config_path.exists():
            # 显示配置
            click.echo(f"配置文件: {config_path}")
            with open(config_path, 'r', encoding='utf-8') as f:
                click.echo(f.read())
        else:
            # 创建配置
            click.echo(f"创建配置文件: {config_path}")
            success = ConfigManager.create_default_config(config_path)
            
            if success:
                click.echo("✓ 配置文件已创建")
            else:
                click.echo("✗ 创建失败", err=True)
    else:
        # 加载并显示当前配置
        manager = ConfigManager()
        config = manager.load()
        
        click.echo("当前配置:")
        click.echo(f"\nSTT:")
        click.echo(f"  引擎: {config.stt.engine}")
        click.echo(f"  语言: {config.stt.language}")
        
        click.echo(f"\nTTS:")
        click.echo(f"  引擎: {config.tts.engine}")
        click.echo(f"  语速: {config.tts.rate}")
        
        click.echo(f"\n唤醒词:")
        click.echo(f"  启用: {config.wake_word.enabled}")
        click.echo(f"  检测器: {config.wake_word.detector_type}")
        click.echo(f"  唤醒词: {', '.join(config.wake_word.wake_words)}")


@voice.command()
@click.option('--stt', is_flag=True, help='测试 STT')
@click.option('--tts', is_flag=True, help='测试 TTS')
@click.option('--wake', is_flag=True, help='测试唤醒词')
@click.option('--all', 'test_all', is_flag=True, help='测试所有功能')
def test(stt, tts, wake, test_all):
    """测试语音功能"""
    async def _test():
        if test_all or stt:
            click.echo("\n测试 STT...")
            await _test_stt()
        
        if test_all or tts:
            click.echo("\n测试 TTS...")
            await _test_tts()
        
        if test_all or wake:
            click.echo("\n测试唤醒词...")
            await _test_wake()
    
    async def _test_stt():
        try:
            from aios.voice import STTManager
            from aios.voice.engines.stt import WhisperSTTEngine
            
            stt = STTManager(engine="whisper")
            stt.register_engine("whisper", WhisperSTTEngine(model_size="tiny"))
            await stt.initialize()
            
            click.echo("  ✓ STT 初始化成功")
            
            await stt.cleanup()
        except Exception as e:
            click.echo(f"  ✗ STT 测试失败: {e}", err=True)
    
    async def _test_tts():
        try:
            from aios.voice import TTSManager
            from aios.voice.engines.tts import NativeTTSEngine
            
            tts = TTSManager(engine="native")
            tts.register_engine("native", NativeTTSEngine())
            await tts.initialize()
            
            click.echo("  ✓ TTS 初始化成功")
            
            # 测试合成
            result = await tts.synthesize("测试")
            if not result.error:
                click.echo("  ✓ TTS 合成成功")
            
            await tts.cleanup()
        except Exception as e:
            click.echo(f"  ✗ TTS 测试失败: {e}", err=True)
    
    async def _test_wake():
        try:
            from aios.voice.wake_word import SimpleWakeWordDetector
            
            detector = SimpleWakeWordDetector(wake_words=["test"])
            await detector.initialize()
            
            click.echo("  ✓ 唤醒词检测器初始化成功")
            
            await detector.cleanup()
        except Exception as e:
            click.echo(f"  ✗ 唤醒词测试失败: {e}", err=True)
    
    asyncio.run(_test())


@voice.command()
def assistant():
    """启动语音助手"""
    async def _assistant():
        from aios.voice import VoiceAssistant, STTManager, TTSManager
        from aios.voice.engines.stt import WhisperSTTEngine
        from aios.voice.engines.tts import NativeTTSEngine
        
        click.echo("启动语音助手...")
        
        # 创建组件
        stt = STTManager(engine="whisper")
        stt.register_engine("whisper", WhisperSTTEngine(model_size="base"))
        
        tts = TTSManager(engine="native")
        tts.register_engine("native", NativeTTSEngine())
        
        assistant = VoiceAssistant(
            stt_manager=stt,
            tts_manager=tts,
            use_simple_wake_detector=True
        )
        
        # 初始化
        await assistant.initialize()
        
        click.echo("✓ 语音助手已启动")
        click.echo("  说 'hey aios' 或 '小爱' 唤醒助手")
        click.echo("  按 Ctrl+C 停止")
        
        # 启动
        try:
            await assistant.start()
        except KeyboardInterrupt:
            click.echo("\n\n停止语音助手...")
        
        await assistant.stop()
        await assistant.cleanup()
        
        click.echo("✓ 语音助手已停止")
    
    asyncio.run(_assistant())


@voice.command()
def info():
    """显示系统信息"""
    from aios.voice.platform import PlatformDetector
    
    info = PlatformDetector.get_info()
    
    click.echo("\n系统信息:")
    click.echo(f"  平台: {info['platform']}")
    click.echo(f"  系统: {info['system']}")
    click.echo(f"  版本: {info['release']}")
    click.echo(f"  架构: {info['machine']}")
    click.echo(f"  处理器: {info['processor']}")
    click.echo(f"  Python: {info['python_version']}")


if __name__ == '__main__':
    voice()
