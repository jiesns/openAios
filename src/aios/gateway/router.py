"""
AIOS v2 消息路由器

负责消息在会话、代理和系统组件之间的路由。
支持多种路由策略和消息转发。
"""

import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


logger = logging.getLogger(__name__)


class RouteType(Enum):
    """路由类型"""
    DIRECT = "direct"          # 直接路由
    BROADCAST = "broadcast"    # 广播
    ROUND_ROBIN = "round_robin"  # 轮询
    PRIORITY = "priority"      # 优先级


@dataclass
class Route:
    """路由规则"""
    source: str
    destination: str
    route_type: RouteType = RouteType.DIRECT
    filter_func: Optional[Callable] = None
    priority: int = 0


@dataclass
class RoutedMessage:
    """路由消息"""
    id: str
    source: str
    destination: str
    content: Any
    metadata: Dict[str, Any]


class MessageRouter:
    """
    消息路由器
    
    管理消息路由规则和消息转发。
    """
    
    def __init__(self):
        """初始化路由器"""
        self._routes: List[Route] = []
        self._handlers: Dict[str, Callable] = {}
        self._message_queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        self._router_task: Optional[asyncio.Task] = None
        
        # 轮询状态
        self._round_robin_index: Dict[str, int] = {}
    
    def add_route(self, source: str, destination: str,
                  route_type: RouteType = RouteType.DIRECT,
                  filter_func: Optional[Callable] = None,
                  priority: int = 0) -> None:
        """
        添加路由规则
        
        Args:
            source: 源地址
            destination: 目标地址
            route_type: 路由类型
            filter_func: 过滤函数
            priority: 优先级
        """
        route = Route(
            source=source,
            destination=destination,
            route_type=route_type,
            filter_func=filter_func,
            priority=priority
        )
        self._routes.append(route)
        
        # 按优先级排序
        self._routes.sort(key=lambda r: r.priority, reverse=True)
        
        logger.debug(f"添加路由: {source} -> {destination} ({route_type.value})")
    
    def remove_route(self, source: str, destination: str) -> bool:
        """
        移除路由规则
        
        Args:
            source: 源地址
            destination: 目标地址
            
        Returns:
            是否成功
        """
        for route in self._routes:
            if route.source == source and route.destination == destination:
                self._routes.remove(route)
                logger.debug(f"移除路由: {source} -> {destination}")
                return True
        return False
    
    def register_handler(self, address: str, handler: Callable) -> None:
        """
        注册消息处理器
        
        Args:
            address: 地址
            handler: 处理函数
        """
        self._handlers[address] = handler
        logger.debug(f"注册处理器: {address}")
    
    def unregister_handler(self, address: str) -> None:
        """
        注销消息处理器
        
        Args:
            address: 地址
        """
        self._handlers.pop(address, None)
        logger.debug(f"注销处理器: {address}")
    
    async def send(self, source: str, destination: str, 
                   content: Any, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        发送消息
        
        Args:
            source: 源地址
            destination: 目标地址
            content: 消息内容
            metadata: 元数据
            
        Returns:
            是否成功
        """
        import uuid
        
        message = RoutedMessage(
            id=str(uuid.uuid4()),
            source=source,
            destination=destination,
            content=content,
            metadata=metadata or {}
        )
        
        await self._message_queue.put(message)
        return True
    
    async def _route_message(self, message: RoutedMessage) -> None:
        """
        路由消息
        
        Args:
            message: 消息对象
        """
        # 查找匹配的路由
        routes = self._find_routes(message.source, message.destination)
        
        if not routes:
            logger.warning(f"未找到路由: {message.source} -> {message.destination}")
            return
        
        # 根据路由类型处理
        for route in routes:
            # 应用过滤器
            if route.filter_func and not route.filter_func(message):
                continue
            
            if route.route_type == RouteType.DIRECT:
                await self._deliver_message(route.destination, message)
            
            elif route.route_type == RouteType.BROADCAST:
                # 广播到所有匹配的目标
                destinations = self._get_broadcast_destinations(route.destination)
                for dest in destinations:
                    await self._deliver_message(dest, message)
            
            elif route.route_type == RouteType.ROUND_ROBIN:
                # 轮询选择目标
                dest = self._get_round_robin_destination(route.destination)
                if dest:
                    await self._deliver_message(dest, message)
            
            elif route.route_type == RouteType.PRIORITY:
                # 优先级路由（已按优先级排序）
                await self._deliver_message(route.destination, message)
                break  # 只路由到第一个匹配的高优先级目标
    
    def _find_routes(self, source: str, destination: str) -> List[Route]:
        """
        查找匹配的路由
        
        Args:
            source: 源地址
            destination: 目标地址
            
        Returns:
            路由列表
        """
        routes = []
        for route in self._routes:
            # 支持通配符匹配
            if self._match_address(source, route.source):
                if self._match_address(destination, route.destination):
                    routes.append(route)
        return routes
    
    def _match_address(self, address: str, pattern: str) -> bool:
        """
        匹配地址模式
        
        Args:
            address: 地址
            pattern: 模式（支持 * 通配符）
            
        Returns:
            是否匹配
        """
        if pattern == "*":
            return True
        if pattern.endswith("*"):
            return address.startswith(pattern[:-1])
        return address == pattern
    
    async def _deliver_message(self, destination: str, message: RoutedMessage) -> None:
        """
        投递消息到目标
        
        Args:
            destination: 目标地址
            message: 消息对象
        """
        handler = self._handlers.get(destination)
        
        if not handler:
            logger.warning(f"未找到处理器: {destination}")
            return
        
        try:
            # 调用处理器
            if asyncio.iscoroutinefunction(handler):
                await handler(message)
            else:
                await asyncio.to_thread(handler, message)
            
            logger.debug(f"消息已投递: {message.id} -> {destination}")
        
        except Exception as e:
            logger.error(f"消息投递失败: {destination}, 错误: {e}")
    
    def _get_broadcast_destinations(self, pattern: str) -> List[str]:
        """
        获取广播目标列表
        
        Args:
            pattern: 地址模式
            
        Returns:
            目标地址列表
        """
        destinations = []
        for address in self._handlers.keys():
            if self._match_address(address, pattern):
                destinations.append(address)
        return destinations
    
    def _get_round_robin_destination(self, pattern: str) -> Optional[str]:
        """
        获取轮询目标
        
        Args:
            pattern: 地址模式
            
        Returns:
            目标地址或 None
        """
        destinations = self._get_broadcast_destinations(pattern)
        
        if not destinations:
            return None
        
        # 获取当前索引
        index = self._round_robin_index.get(pattern, 0)
        
        # 选择目标
        destination = destinations[index % len(destinations)]
        
        # 更新索引
        self._round_robin_index[pattern] = (index + 1) % len(destinations)
        
        return destination
    
    async def _router_loop(self) -> None:
        """路由器主循环"""
        logger.info("路由器循环启动")
        
        while self._running:
            try:
                # 等待消息
                message = await asyncio.wait_for(
                    self._message_queue.get(),
                    timeout=1.0
                )
                
                # 路由消息
                await self._route_message(message)
            
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"路由器循环错误: {e}", exc_info=True)
        
        logger.info("路由器循环停止")
    
    async def start(self) -> None:
        """启动路由器"""
        if self._running:
            logger.warning("路由器已在运行")
            return
        
        self._running = True
        self._router_task = asyncio.create_task(self._router_loop())
        
        logger.info("路由器已启动")
    
    async def stop(self) -> None:
        """停止路由器"""
        if not self._running:
            logger.warning("路由器未运行")
            return
        
        self._running = False
        
        if self._router_task:
            await self._router_task
            self._router_task = None
        
        logger.info("路由器已停止")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计数据
        """
        return {
            "running": self._running,
            "routes": len(self._routes),
            "handlers": len(self._handlers),
            "queue_size": self._message_queue.qsize()
        }
    
    def __repr__(self) -> str:
        status = "运行中" if self._running else "已停止"
        return f"MessageRouter(status={status}, routes={len(self._routes)}, handlers={len(self._handlers)})"
