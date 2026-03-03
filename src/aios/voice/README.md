# AIOS 语音交互系统

## 简介

语音交互系统为 AIOS v2 提供完整的语音输入输出能力，支持多平台、多引擎、实时流式处理。

## 功能特性

### 语音输入（STT - Speech-to-Text）
- 🎤 实时语音识别（流式 STT）
- 📁 音频文件转文字（批量 STT）
- 🌍 多语言支持（中文、英文、日文等）
- 🔊 语音活动检测（VAD）
- 🎯 多引擎支持（Whisper、Azure、Google）

### 语音输出（TTS - Text-to-Speech）
- 🔊 文本转语音
- 🎭 多种语音选择
- ⚡ 流式合成（边生成边播放）
- 🎚️ 语速和音调调整
- 🌐 多引擎支持（Azure、Google、ElevenLabs、系统原生）

### 唤醒词检测
- 👂 后台持续监听
- 🎯 自定义唤醒词
- ⚙️ 灵敏度配置
- 🔋 低功耗模式

### 音频管理
- 🎧 设备检测和管理
- 🔄 音频格式转换
- 📊 音频质量优化（噪音抑制、回声消除）
- 💾 音频流处理

## 项目状态

**当前版本**: 0.4.0  
**开发状态**: 🚧 开发中（50% 完成）

### 实现进度

#### 阶段 1：基础设施和音频管理 ✅
- ✅ 音频管理器（AudioManager）
- ✅ 语音活动检测（VAD）
- ✅ 音频质量优化工具

#### 阶段 2：STT 引擎集成 ✅
- ✅ STT 引擎接口
- ✅ Whisper STT 引擎
- ✅ Azure Speech STT 引擎
- ✅ Google Cloud Speech STT 引擎
- ✅ STT 管理器

#### 阶段 3：TTS 引擎集成 ✅
- ✅ TTS 引擎接口
- ✅ Azure Speech TTS 引擎
- ✅ Google Cloud TTS 引擎
- ✅ 系统原生 TTS 引擎
- ✅ TTS 管理器

#### 阶段 4：唤醒词检测 ✅
- ✅ 唤醒词检测器（Porcupine + 简单检测器）
- ✅ 后台持续监听

#### 阶段 5：语音助手核心 ✅
- ✅ VoiceAssistant 核心类
- ✅ 语音会话管理
- ✅ 状态机和指令处理

#### 阶段 6：配置管理 🚧
- ✅ 配置管理器
- ✅ YAML/JSON 配置文件
- ✅ 环境变量支持
- ⏳ 热更新

#### 阶段 7-10：多平台、CLI、文档等 ⏳

## 模块结构

```
voice/
├── __init__.py              # 模块导出
├── README.md                # 本文件
├── engines/                 # 引擎实现
│   ├── __init__.py
│   ├── stt/                 # STT 引擎
│   │   ├── base.py          # STT 基类
│   │   ├── whisper.py       # Whisper 引擎
│   │   ├── azure.py         # Azure 引擎
│   │   └── google.py        # Google 引擎
│   └── tts/                 # TTS 引擎
│       ├── base.py          # TTS 基类
│       ├── azure.py         # Azure 引擎
│       ├── google.py        # Google 引擎
│       ├── elevenlabs.py    # ElevenLabs 引擎
│       └── native.py        # 系统原生 TTS
├── utils/                   # 工具模块
│   ├── __init__.py
│   ├── audio_manager.py     # 音频管理器
│   ├── vad.py               # 语音活动检测
│   └── audio_quality.py     # 音频质量优化
├── assistant.py             # 语音助手
├── stt_manager.py           # STT 管理器
├── tts_manager.py           # TTS 管理器
└── wake_word.py             # 唤醒词检测
```

## 快速开始

> 注意：系统正在开发中，API 可能会变化。

### 安装依赖

```bash
# 基础依赖
pip install pyaudio sounddevice librosa pydub

# STT 引擎
pip install openai-whisper faster-whisper
pip install azure-cognitiveservices-speech
pip install google-cloud-speech

# TTS 引擎
pip install pyttsx3
pip install elevenlabs

# 音频处理
pip install webrtcvad noisereduce

# 配置管理
pip install pyyaml
```

### 配置文件

创建配置文件 `voice.yaml`：

```yaml
# STT 配置
stt:
  engine: whisper
  language: zh-CN
  model_size: base

# TTS 配置
tts:
  engine: native
  rate: 1.0

# 唤醒词配置
wake_word:
  enabled: true
  detector_type: simple
  wake_words:
    - hey aios
    - 小爱

# 助手配置
assistant:
  command_timeout: 5.0
  context_window: 5
```

配置文件位置（按优先级）：
1. `~/.aios/voice.yaml` (用户配置)
2. `./config/voice.yaml` (项目配置)
3. `./voice.yaml` (当前目录)

### 基本使用

```python
from aios.voice import VoiceAssistant, STTManager, TTSManager
from aios.voice.engines.stt import WhisperSTTEngine
from aios.voice.engines.tts import NativeTTSEngine
from aios.voice.config import ConfigManager

# 方式 1: 使用配置文件
config_manager = ConfigManager()
config = config_manager.load()

# 创建 STT 管理器
stt_manager = STTManager(engine=config.stt.engine, language=config.stt.language)
stt_manager.register_engine("whisper", WhisperSTTEngine(model_size=config.stt.model_size))

# 创建 TTS 管理器
tts_manager = TTSManager(engine=config.tts.engine)
tts_manager.register_engine("native", NativeTTSEngine())

# 创建语音助手
assistant = VoiceAssistant(
    stt_manager=stt_manager,
    tts_manager=tts_manager,
    use_simple_wake_detector=True,
    command_timeout=config.assistant.command_timeout
)

# 初始化和启动
await assistant.initialize()
await assistant.start()

# 方式 2: 直接使用（无配置文件）
stt = STTManager(engine="whisper", language="zh-CN")
stt.register_engine("whisper", WhisperSTTEngine())

tts = TTSManager(engine="native")
tts.register_engine("native", NativeTTSEngine())

assistant = VoiceAssistant(stt, tts)
await assistant.initialize()
await assistant.start()
```

## 技术栈

- **音频处理**: PyAudio, sounddevice, librosa, pydub
- **STT 引擎**: OpenAI Whisper, Azure Speech, Google Cloud Speech
- **TTS 引擎**: Azure Speech, Google Cloud TTS, ElevenLabs, 系统原生
- **VAD**: webrtcvad, silero-vad
- **唤醒词**: Porcupine (Picovoice)
- **音频优化**: noisereduce

## 文档

详细文档请参考：
- [需求文档](../../../.kiro/specs/voice-interaction-02/requirements.md)
- [设计文档](../../../.kiro/specs/voice-interaction-02/design.md)
- [任务列表](../../../.kiro/specs/voice-interaction-02/tasks.md)

## 许可证

MIT License
