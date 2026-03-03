"""
语音助手核心

整合 STT、TTS 和唤醒词检测，提供完整的语音交互能力。
"""

import asyncio
import logging
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from .stt_manager import STTManager
from .tts_manager import TTSManager
from .wake_word import WakeWordDetector, SimpleWakeWordDetector
from .utils import AudioManager

logger = logging.getLogger(__name__)


class AssistantState(Enum):
    """助手状态"""
    IDLE = "idle"                    # 空闲
    LISTENING_WAKE = "listening_wake"  # 监听唤醒词
    LISTENING_COMMAND = "listening_command"  # 监听指令
    PROCESSING = "processing"        # 处理中
    SPEAKING = "speaking"            # 说话中
    ERROR = "error"                  # 错误


@dataclass
class VoiceSession:
    """语音会话"""
    session_id: str
    start_time: datetime
    wake_word: str
    user_input: str = ""
    assistant_response: str = ""
    state: AssistantState = AssistantState.IDLE
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class VoiceAssistant:
    """语音助手"""
    
    def __init__(
        self,
        stt_manager: STTManager,
        tts_manager: TTSManager,
        wake_detector: Optional[WakeWordDetector] = None,
        use_simple_wake_detector: bool = True,
        command_timeout: float = 5.0,
        context_window: int = 5
    ):
        """
        初始化语音助手
        
        Args:
            stt_manager: STT 管理器
            tts_manager: TTS 管理器
            wake_detector: 唤醒词检测器（可选）
            use_simple_wake_detector: 是否使用简单检测器
            command_timeout: 指令超时时间（秒）
            context_window: 对话上下文窗口大小
        """
        self.stt = stt_manager
        self.tts = tts_manager
        self.wake_detector = wake_detector
        self.use_simple_wake_detector = use_simple_wake_detector
        self.command_timeout = command_timeout
        self.context_window = context_window
        
        self._state = AssistantState.IDLE
        self._current_session: Optional[VoiceSession] = None
        self._session_history: List[VoiceSession] = []
        self._command_handler: Optional[Callable] = None
        self._audio_manager = None
        self._is_running = False
        
    @property
    def state(self) -> AssistantState:
        """当前状态"""
        return self._state
    
    @property
    def current_session(self) -> Optional[VoiceSession]:
        """当前会话"""
        return self._current_session
    
    async def initialize(self) -> None:
        """初始化助手"""
        try:
            # 初始化 STT 和 TTS
            await self.stt.initialize()
            await self.tts.initialize()
            
            # 初始化唤醒词检测器
            if not self.wake_detector and self.use_simple_wake_detector:
                self.wake_detector = SimpleWakeWordDetector(
                    wake_words=["hey aios", "小爱"]
                )
            
            if self.wake_detector:
                await self.wake_detector.initialize()
            
            # 初始化音频管理器
            self._audio_manager = AudioManager(sample_rate=16000)
            
            logger.info("语音助手初始化成功")
            
        except Exception as e:
            logger.error(f"语音助手初始化失败: {e}")
            raise
    
    def set_command_handler(
        self,
        handler: Callable[[str, VoiceSession], str]
    ) -> None:
        """
        设置指令处理器
        
        Args:
            handler: 指令处理函数，接收用户输入和会话，返回响应文本
        """
        self._command_handler = handler
    
    async def start(self) -> None:
        """启动助手"""
        if self._is_running:
            logger.warning("助手已在运行中")
            return
        
        self._is_running = True
        self._state = AssistantState.LISTENING_WAKE
        
        logger.info("语音助手已启动")
        
        # 播放启动提示
        await self.tts.speak("语音助手已启动")
        
        # 开始监听唤醒词
        if self.wake_detector:
            await self.wake_detector.start_listening(self._on_wake_word)
        else:
            logger.warning("未配置唤醒词检测器，直接进入监听模式")
            await self._listen_for_command()
    
    async def stop(self) -> None:
        """停止助手"""
        if not self._is_running:
            return
        
        self._is_running = False
        self._state = AssistantState.IDLE
        
        # 停止唤醒词检测
        if self.wake_detector:
            await self.wake_detector.stop_listening()
        
        # 播放停止提示
        await self.tts.speak("语音助手已停止")
        
        logger.info("语音助手已停止")
    
    def _on_wake_word(self, wake_word: str) -> None:
        """唤醒词检测回调"""
        logger.info(f"检测到唤醒词: {wake_word}")
        
        # 创建新会话
        import uuid
        session_id = str(uuid.uuid4())
        
        self._current_session = VoiceSession(
            session_id=session_id,
            start_time=datetime.now(),
            wake_word=wake_word,
            state=AssistantState.LISTENING_COMMAND
        )
        
        # 异步处理
        asyncio.create_task(self._handle_wake_word())
    
    async def _handle_wake_word(self) -> None:
        """处理唤醒词"""
        try:
            # 播放确认音
            await self.tts.speak("我在听")
            
            # 监听用户指令
            await self._listen_for_command()
            
        except Exception as e:
            logger.error(f"处理唤醒词失败: {e}")
            self._state = AssistantState.ERROR
    
    async def _listen_for_command(self) -> None:
        """监听用户指令"""
        if not self._current_session:
            # 创建临时会话
            import uuid
            self._current_session = VoiceSession(
                session_id=str(uuid.uuid4()),
                start_time=datetime.now(),
                wake_word="direct",
                state=AssistantState.LISTENING_COMMAND
            )
        
        self._state = AssistantState.LISTENING_COMMAND
        
        try:
            # 录制音频
            logger.info("开始录制用户指令...")
            audio_data = await self._record_audio(timeout=self.command_timeout)
            
            if not audio_data:
                logger.warning("未录制到音频")
                await self.tts.speak("抱歉，我没有听到您的指令")
                self._state = AssistantState.LISTENING_WAKE
                return
            
            # 转录
            self._state = AssistantState.PROCESSING
            logger.info("正在识别...")
            
            result = await self.stt.transcribe(audio_data)
            user_input = result.text.strip()
            
            if not user_input:
                logger.warning("识别结果为空")
                await self.tts.speak("抱歉，我没有听清楚")
                self._state = AssistantState.LISTENING_WAKE
                return
            
            logger.info(f"用户说: {user_input}")
            self._current_session.user_input = user_input
            
            # 处理指令
            response = await self._process_command(user_input)
            
            # 播放响应
            if response:
                self._state = AssistantState.SPEAKING
                self._current_session.assistant_response = response
                await self.tts.speak(response)
            
            # 保存会话历史
            self._session_history.append(self._current_session)
            if len(self._session_history) > self.context_window:
                self._session_history.pop(0)
            
            # 重置状态
            self._current_session = None
            self._state = AssistantState.LISTENING_WAKE
            
        except Exception as e:
            logger.error(f"监听指令失败: {e}")
            self._state = AssistantState.ERROR
            await self.tts.speak("抱歉，出现了错误")
            self._state = AssistantState.LISTENING_WAKE
    
    async def _record_audio(
        self,
        timeout: float = 5.0
    ) -> Optional[bytes]:
        """
        录制音频
        
        Args:
            timeout: 超时时间（秒）
        
        Returns:
            bytes: 音频数据
        """
        try:
            audio_data = bytearray()
            duration = timeout
            chunks = int(duration * 16000 / 1024)
            
            async for chunk in self._audio_manager.record_stream():
                audio_data.extend(chunk)
                chunks -= 1
                if chunks <= 0:
                    break
            
            return bytes(audio_data) if audio_data else None
            
        except Exception as e:
            logger.error(f"录制音频失败: {e}")
            return None
    
    async def _process_command(self, user_input: str) -> str:
        """
        处理用户指令
        
        Args:
            user_input: 用户输入
        
        Returns:
            str: 响应文本
        """
        try:
            # 使用自定义处理器
            if self._command_handler:
                response = self._command_handler(user_input, self._current_session)
                return response
            
            # 默认处理器
            return await self._default_command_handler(user_input)
            
        except Exception as e:
            logger.error(f"处理指令失败: {e}")
            return "抱歉，我无法处理这个指令"
    
    async def _default_command_handler(self, user_input: str) -> str:
        """默认指令处理器"""
        user_input_lower = user_input.lower()
        
        # 简单的指令匹配
        if "你好" in user_input_lower or "hello" in user_input_lower:
            return "你好！我是 AIOS 语音助手，有什么可以帮您的吗？"
        
        elif "时间" in user_input_lower or "几点" in user_input_lower:
            from datetime import datetime
            now = datetime.now()
            return f"现在是 {now.strftime('%H点%M分')}"
        
        elif "日期" in user_input_lower or "今天" in user_input_lower:
            from datetime import datetime
            now = datetime.now()
            return f"今天是 {now.strftime('%Y年%m月%d日')}"
        
        elif "天气" in user_input_lower:
            return "抱歉，我还不能查询天气信息"
        
        elif "再见" in user_input_lower or "拜拜" in user_input_lower:
            return "再见！很高兴为您服务"
        
        else:
            return f"您说的是：{user_input}。抱歉，我还不能理解这个指令"
    
    async def speak(self, text: str) -> None:
        """
        直接说话（不需要唤醒词）
        
        Args:
            text: 要说的文本
        """
        self._state = AssistantState.SPEAKING
        await self.tts.speak(text)
        self._state = AssistantState.IDLE
    
    async def listen_once(self, timeout: float = 5.0) -> Optional[str]:
        """
        监听一次（不需要唤醒词）
        
        Args:
            timeout: 超时时间（秒）
        
        Returns:
            str: 识别的文本
        """
        self._state = AssistantState.LISTENING_COMMAND
        
        # 录制音频
        audio_data = await self._record_audio(timeout=timeout)
        
        if not audio_data:
            self._state = AssistantState.IDLE
            return None
        
        # 转录
        self._state = AssistantState.PROCESSING
        result = await self.stt.transcribe(audio_data)
        
        self._state = AssistantState.IDLE
        return result.text.strip()
    
    def get_session_history(self) -> List[VoiceSession]:
        """获取会话历史"""
        return self._session_history.copy()
    
    def clear_session_history(self) -> None:
        """清空会话历史"""
        self._session_history.clear()
        logger.info("会话历史已清空")
    
    async def cleanup(self) -> None:
        """清理资源"""
        try:
            # 停止助手
            await self.stop()
            
            # 清理组件
            await self.stt.cleanup()
            await self.tts.cleanup()
            
            if self.wake_detector:
                await self.wake_detector.cleanup()
            
            logger.info("语音助手已清理")
            
        except Exception as e:
            logger.error(f"语音助手清理失败: {e}")
