"""
AIOS v2 事件循环模块

提供异步事件驱动的核心循环机制。
支持事件注册、分发和处理。
"""

import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


logger = logging.getLogger(__name__)


class EventType(Enum):
    """事件类型枚举"""
    # 系统事件
    SYSTEM_START = "system.start"
    SYSTEM_STOP = "system.stop"
    SYSTEM_ERROR = "system.error"
    
    # 会话事件
    SESSION_CREATE = "session.create"
    SESSION_CLOSE = "session.close"
    SESSION_MESSAGE = "session.message"
    
    # 代理事件
    AGENT_CREATE = "agent.create"
    AGENT_DESTROY = "agent.destroy"
    AGENT_MESSAGE = "agent.message"
    AGENT_RESPONSE = "agent.response"
    
    # 任务事件
    TASK_CREATE = "task.create"
    TASK_START = "task.start"
    TASK_COMPLETE = "task.complete"
    TASK_ERROR = "task.error"
    
    # 心跳事件
    HEARTBEAT_TICK = "heartbeat.tick"
    HEARTBEAT_REPORT = "heartbeat.report"


@dataclass
class Event:
    """事件数据类"""
    type: EventType
    data: Dict[str, Any]
    timestamp: datetime
    source: Optional[str] = None
    
    def __post_init__(self):
        """初始化后处理"""
        if not isinstance(self.timestamp, datetime):
            self.timestamp = datetime.now()


EventHandler = Callable[[Event], Any]


class EventLoop:
    """
    事件循环
    
    异步事件驱动的核心循环，负责事件的注册、分发和处理。
    """
    
    def __init__(self):
        """初始化事件循环"""
        self._handlers: Dict[EventType, List[EventHandler]] = {}
        self._running = False
        self._queue: asyncio.Queue = asyncio.Queue()
        self._tasks: Set[asyncio.Task] = set()
        self._loop: Optional[asyncio.AbstractEventLoop] = None
    
    def register(self, event_type: EventType, handler: EventHandler) -> None:
        """
        注册事件处理器
        
        Args:
            event_type: 事件类型
            handler: 事件处理函数
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        
        self._handlers[event_type].append(handler)
        logger.debug(f"注册事件处理器: {event_type.value} -> {handler.__name__}")
    
    def unregister(self, event_type: EventType, handler: EventHandler) -> None:
        """
        注销事件处理器
        
        Args:
            event_type: 事件类型
            handler: 事件处理函数
        """
        if event_type in self._handlers:
            try:
                self._handlers[event_type].remove(handler)
                logger.debug(f"注销事件处理器: {event_type.value} -> {handler.__name__}")
            except ValueError:
                logger.warning(f"处理器不存在: {event_type.value} -> {handler.__name__}")
    
    async def emit(self, event_type: EventType, data: Dict[str, Any], 
                   source: Optional[str] = None) -> None:
        """
        发送事件
        
        Args:
            event_type: 事件类型
            data: 事件数据
            source: 事件源
        """
        event = Event(
            type=event_type,
            data=data,
            timestamp=datetime.now(),
            source=source
        )
        
        await self._queue.put(event)
        logger.debug(f"发送事件: {event_type.value} from {source}")
    
    async def _process_event(self, event: Event) -> None:
        """
        处理单个事件
        
        Args:
            event: 事件对象
        """
        handlers = self._handlers.get(event.type, [])
        
        if not handlers:
            logger.debug(f"没有处理器处理事件: {event.type.value}")
            return
        
        # 并发执行所有处理器
        tasks = []
        for handler in handlers:
            try:
                # 判断是否为协程函数
                if asyncio.iscoroutinefunction(handler):
                    task = asyncio.create_task(handler(event))
                else:
                    # 同步函数在线程池中执行
                    task = asyncio.create_task(
                        asyncio.to_thread(handler, event)
                    )
                tasks.append(task)
            except Exception as e:
                logger.error(f"创建处理器任务失败: {handler.__name__}, 错误: {e}")
        
        # 等待所有处理器完成
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 检查错误
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    handler_name = handlers[i].__name__
                    logger.error(f"事件处理器执行失败: {handler_name}, 错误: {result}")
    
    async def _event_loop(self) -> None:
        """事件循环主函数"""
        logger.info("事件循环启动")
        
        while self._running:
            try:
                # 等待事件，设置超时以便检查 _running 状态
                event = await asyncio.wait_for(
                    self._queue.get(),
                    timeout=1.0
                )
                
                # 处理事件
                await self._process_event(event)
                
            except asyncio.TimeoutError:
                # 超时，继续循环
                continue
            except Exception as e:
                logger.error(f"事件循环错误: {e}", exc_info=True)
        
        logger.info("事件循环停止")
    
    async def start(self) -> None:
        """启动事件循环"""
        if self._running:
            logger.warning("事件循环已在运行")
            return
        
        self._running = True
        self._loop = asyncio.get_running_loop()
        
        # 创建事件循环任务
        task = asyncio.create_task(self._event_loop())
        self._tasks.add(task)
        
        # 发送系统启动事件
        await self.emit(EventType.SYSTEM_START, {})
        
        logger.info("事件循环已启动")
    
    async def stop(self) -> None:
        """停止事件循环"""
        if not self._running:
            logger.warning("事件循环未运行")
            return
        
        logger.info("正在停止事件循环...")
        
        # 发送系统停止事件
        await self.emit(EventType.SYSTEM_STOP, {})
        
        # 停止循环
        self._running = False
        
        # 等待所有任务完成
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)
            self._tasks.clear()
        
        logger.info("事件循环已停止")
    
    def is_running(self) -> bool:
        """
        检查事件循环是否运行
        
        Returns:
            是否运行
        """
        return self._running
    
    def get_handler_count(self, event_type: EventType) -> int:
        """
        获取指定事件类型的处理器数量
        
        Args:
            event_type: 事件类型
            
        Returns:
            处理器数量
        """
        return len(self._handlers.get(event_type, []))
    
    def clear_handlers(self, event_type: Optional[EventType] = None) -> None:
        """
        清除事件处理器
        
        Args:
            event_type: 事件类型，如果为 None 则清除所有
        """
        if event_type is None:
            self._handlers.clear()
            logger.info("清除所有事件处理器")
        else:
            self._handlers.pop(event_type, None)
            logger.info(f"清除事件处理器: {event_type.value}")
    
    async def wait_for_event(self, event_type: EventType, 
                            timeout: Optional[float] = None) -> Optional[Event]:
        """
        等待特定事件
        
        Args:
            event_type: 事件类型
            timeout: 超时时间（秒）
            
        Returns:
            事件对象或 None（超时）
        """
        future = asyncio.Future()
        
        async def handler(event: Event):
            if not future.done():
                future.set_result(event)
        
        # 临时注册处理器
        self.register(event_type, handler)
        
        try:
            if timeout:
                event = await asyncio.wait_for(future, timeout=timeout)
            else:
                event = await future
            return event
        except asyncio.TimeoutError:
            return None
        finally:
            # 注销临时处理器
            self.unregister(event_type, handler)
    
    def __repr__(self) -> str:
        status = "运行中" if self._running else "已停止"
        handler_count = sum(len(handlers) for handlers in self._handlers.values())
        return f"EventLoop(status={status}, handlers={handler_count})"


# 全局事件循环实例
_event_loop: Optional[EventLoop] = None


def get_event_loop() -> EventLoop:
    """
    获取全局事件循环实例
    
    Returns:
        事件循环实例
    """
    global _event_loop
    if _event_loop is None:
        _event_loop = EventLoop()
    return _event_loop
