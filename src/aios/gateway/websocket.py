"""
AIOS v2 WebSocket 服务器

提供 WebSocket 接口，支持实时双向通信。
用于客户端与 Gateway 的连接。
"""

import asyncio
import json
import logging
from typing import Any, Dict, Optional, Set
from datetime import datetime

try:
    import websockets
    from websockets.asyncio.server import ServerConnection as WebSocketServerProtocol
    WEBSOCKETS_AVAILABLE = True
except ImportError:
    try:
        # 回退到旧版本
        from websockets.server import WebSocketServerProtocol
        WEBSOCKETS_AVAILABLE = True
    except ImportError:
        WEBSOCKETS_AVAILABLE = False
        WebSocketServerProtocol = Any


logger = logging.getLogger(__name__)


class WebSocketServer:
    """
    WebSocket 服务器
    
    处理客户端连接和消息传输。
    """
    
    def __init__(self, host: str = "127.0.0.1", port: int = 18789, gateway=None):
        """
        初始化 WebSocket 服务器
        
        Args:
            host: 监听地址
            port: 监听端口
            gateway: Gateway 实例
        """
        if not WEBSOCKETS_AVAILABLE:
            raise ImportError("websockets 库未安装，请运行: pip install websockets")
        
        self.host = host
        self.port = port
        self.gateway = gateway
        
        # 连接管理
        self.connections: Dict[str, WebSocketServerProtocol] = {}  # session_id -> websocket
        self.session_connections: Dict[WebSocketServerProtocol, str] = {}  # websocket -> session_id
        
        # 服务器状态
        self.server = None
        self.running = False
        
        # 统计信息
        self.stats = {
            "total_connections": 0,
            "messages_sent": 0,
            "messages_received": 0,
            "errors": 0
        }
    
    async def start(self) -> None:
        """启动 WebSocket 服务器"""
        if self.running:
            logger.warning("WebSocket 服务器已在运行")
            return
        
        logger.info(f"正在启动 WebSocket 服务器: {self.host}:{self.port}")
        
        try:
            self.server = await websockets.serve(
                self._handle_connection,
                self.host,
                self.port
            )
            
            self.running = True
            logger.info(f"WebSocket 服务器已启动: ws://{self.host}:{self.port}")
        
        except Exception as e:
            logger.error(f"启动 WebSocket 服务器失败: {e}")
            raise
    
    async def stop(self) -> None:
        """停止 WebSocket 服务器"""
        if not self.running:
            logger.warning("WebSocket 服务器未运行")
            return
        
        logger.info("正在停止 WebSocket 服务器...")
        
        # 关闭所有连接
        for websocket in list(self.session_connections.keys()):
            await websocket.close()
        
        # 停止服务器
        if self.server:
            self.server.close()
            await self.server.wait_closed()
        
        self.running = False
        logger.info("WebSocket 服务器已停止")
    
    async def _handle_connection(self, websocket: WebSocketServerProtocol, path: str) -> None:
        """
        处理客户端连接
        
        Args:
            websocket: WebSocket 连接
            path: 请求路径
        """
        session_id = None
        
        try:
            logger.info(f"新连接: {websocket.remote_address}")
            self.stats["total_connections"] += 1
            
            # 等待认证消息
            auth_message = await asyncio.wait_for(
                websocket.recv(),
                timeout=10.0
            )
            
            # 解析认证消息
            auth_data = json.loads(auth_message)
            
            if auth_data.get("type") != "auth":
                await self._send_error(websocket, "需要认证")
                return
            
            # 创建或获取会话
            user_id = auth_data.get("user_id", "anonymous")
            session_id = auth_data.get("session_id")
            
            if not session_id and self.gateway:
                # 创建新会话
                session_id = await self.gateway.create_session(user_id)
            
            # 注册连接
            self.connections[session_id] = websocket
            self.session_connections[websocket] = session_id
            
            # 发送认证成功消息
            await self._send_message(websocket, {
                "type": "auth_success",
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            })
            
            logger.info(f"会话已连接: {session_id}")
            
            # 处理消息循环
            await self._message_loop(websocket, session_id)
        
        except asyncio.TimeoutError:
            logger.warning("认证超时")
            await self._send_error(websocket, "认证超时")
        
        except json.JSONDecodeError:
            logger.warning("无效的 JSON 消息")
            await self._send_error(websocket, "无效的消息格式")
        
        except Exception as e:
            logger.error(f"连接处理错误: {e}", exc_info=True)
            self.stats["errors"] += 1
        
        finally:
            # 清理连接
            if session_id:
                self.connections.pop(session_id, None)
            self.session_connections.pop(websocket, None)
            
            logger.info(f"连接已关闭: {websocket.remote_address}")
    
    async def _message_loop(self, websocket: WebSocketServerProtocol, session_id: str) -> None:
        """
        消息处理循环
        
        Args:
            websocket: WebSocket 连接
            session_id: 会话 ID
        """
        try:
            async for message in websocket:
                try:
                    # 解析消息
                    data = json.loads(message)
                    self.stats["messages_received"] += 1
                    
                    # 处理消息
                    await self._handle_message(websocket, session_id, data)
                
                except json.JSONDecodeError:
                    await self._send_error(websocket, "无效的消息格式")
                
                except Exception as e:
                    logger.error(f"消息处理错误: {e}", exc_info=True)
                    await self._send_error(websocket, f"处理错误: {str(e)}")
        
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"连接已关闭: {session_id}")
    
    async def _handle_message(self, websocket: WebSocketServerProtocol, 
                            session_id: str, data: Dict[str, Any]) -> None:
        """
        处理客户端消息
        
        Args:
            websocket: WebSocket 连接
            session_id: 会话 ID
            data: 消息数据
        """
        message_type = data.get("type")
        
        if message_type == "ping":
            # 心跳
            await self._send_message(websocket, {
                "type": "pong",
                "timestamp": datetime.now().isoformat()
            })
        
        elif message_type == "message":
            # 用户消息
            content = data.get("content", "")
            
            if self.gateway:
                # 发送到 Gateway
                await self.gateway.send_message(
                    session_id,
                    content,
                    role="user",
                    metadata=data.get("metadata")
                )
                
                # 确认收到
                await self._send_message(websocket, {
                    "type": "message_ack",
                    "timestamp": datetime.now().isoformat()
                })
        
        elif message_type == "command":
            # 命令消息
            command = data.get("command")
            await self._handle_command(websocket, session_id, command, data.get("params", {}))
        
        else:
            await self._send_error(websocket, f"未知的消息类型: {message_type}")
    
    async def _handle_command(self, websocket: WebSocketServerProtocol,
                            session_id: str, command: str, params: Dict[str, Any]) -> None:
        """
        处理命令
        
        Args:
            websocket: WebSocket 连接
            session_id: 会话 ID
            command: 命令名称
            params: 命令参数
        """
        if command == "get_history":
            # 获取历史消息
            if self.gateway:
                messages = await self.gateway.session_manager.get_messages(
                    session_id,
                    limit=params.get("limit", 50)
                )
                
                await self._send_message(websocket, {
                    "type": "history",
                    "messages": [m.to_dict() for m in messages]
                })
        
        elif command == "get_status":
            # 获取状态
            if self.gateway:
                stats = self.gateway.get_statistics()
                await self._send_message(websocket, {
                    "type": "status",
                    "data": stats
                })
        
        else:
            await self._send_error(websocket, f"未知的命令: {command}")
    
    async def _send_message(self, websocket: WebSocketServerProtocol, 
                          data: Dict[str, Any]) -> None:
        """
        发送消息到客户端
        
        Args:
            websocket: WebSocket 连接
            data: 消息数据
        """
        try:
            message = json.dumps(data, ensure_ascii=False)
            await websocket.send(message)
            self.stats["messages_sent"] += 1
        
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            self.stats["errors"] += 1
    
    async def _send_error(self, websocket: WebSocketServerProtocol, error: str) -> None:
        """
        发送错误消息
        
        Args:
            websocket: WebSocket 连接
            error: 错误信息
        """
        await self._send_message(websocket, {
            "type": "error",
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
    
    async def broadcast(self, data: Dict[str, Any], 
                       exclude: Optional[Set[str]] = None) -> None:
        """
        广播消息到所有连接
        
        Args:
            data: 消息数据
            exclude: 排除的会话 ID 集合
        """
        exclude = exclude or set()
        
        for session_id, websocket in self.connections.items():
            if session_id not in exclude:
                await self._send_message(websocket, data)
    
    async def send_to_session(self, session_id: str, data: Dict[str, Any]) -> bool:
        """
        发送消息到指定会话
        
        Args:
            session_id: 会话 ID
            data: 消息数据
            
        Returns:
            是否成功
        """
        websocket = self.connections.get(session_id)
        
        if not websocket:
            logger.warning(f"会话未连接: {session_id}")
            return False
        
        await self._send_message(websocket, data)
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计数据
        """
        return {
            "running": self.running,
            "active_connections": len(self.connections),
            "total_connections": self.stats["total_connections"],
            "messages_sent": self.stats["messages_sent"],
            "messages_received": self.stats["messages_received"],
            "errors": self.stats["errors"]
        }
    
    def __repr__(self) -> str:
        status = "运行中" if self.running else "已停止"
        return f"WebSocketServer(status={status}, connections={len(self.connections)})"
