"""
HTTP 适配器

提供基于 HTTP 的简单 API 接口。
"""

import asyncio
import logging
from typing import Callable, Awaitable, Dict, Optional
from datetime import datetime
import json

from .base import BaseAdapter, AdapterMessage

logger = logging.getLogger(__name__)


class HTTPAdapter(BaseAdapter):
    """HTTP 适配器"""
    
    def __init__(
        self,
        agent_callback: Callable[[str, str, str], Awaitable[str]],
        host: str = "0.0.0.0",
        port: int = 8080
    ):
        """
        初始化 HTTP 适配器
        
        Args:
            agent_callback: 代理回调函数
            host: 监听地址
            port: 监听端口
        """
        super().__init__(agent_callback)
        self.host = host
        self.port = port
        self._server: Optional[asyncio.Server] = None
        self._sessions: Dict[str, list] = {}  # 用户会话历史
    
    async def start(self) -> None:
        """启动 HTTP 服务器"""
        if self._running:
            logger.warning("HTTP 适配器已在运行")
            return
        
        try:
            # 创建简单的 TCP 服务器
            self._server = await asyncio.start_server(
                self._handle_client,
                self.host,
                self.port
            )
            
            self._running = True
            logger.info(f"HTTP 适配器已启动: http://{self.host}:{self.port}")
            
        except Exception as e:
            logger.error(f"启动 HTTP 适配器失败: {e}", exc_info=True)
            raise
    
    async def stop(self) -> None:
        """停止 HTTP 服务器"""
        if not self._running:
            return
        
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None
        
        self._running = False
        logger.info("HTTP 适配器已停止")
    
    async def send_message(
        self,
        user_id: str,
        content: str,
        **kwargs
    ) -> bool:
        """
        发送消息（存储到会话历史）
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            
        Returns:
            是否发送成功
        """
        try:
            if user_id not in self._sessions:
                self._sessions[user_id] = []
            
            self._sessions[user_id].append({
                'role': 'assistant',
                'content': content,
                'timestamp': datetime.now().isoformat()
            })
            
            return True
            
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False
    
    async def _handle_client(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter
    ):
        """
        处理客户端连接
        
        Args:
            reader: 读取流
            writer: 写入流
        """
        client_addr = writer.get_extra_info('peername')
        logger.info(f"📥 收到来自 {client_addr} 的连接")
        
        try:
            # 读取请求
            request_line = await reader.readline()
            request_line = request_line.decode('utf-8').strip()
            logger.info(f"📨 请求行: {request_line}")
            
            # 读取请求头
            headers = {}
            while True:
                line = await reader.readline()
                line = line.decode('utf-8').strip()
                if not line:
                    break
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip().lower()] = value.strip()
            
            logger.debug(f"📋 请求头: {headers}")
            
            # 读取请求体
            content_length = int(headers.get('content-length', 0))
            body = b''
            if content_length > 0:
                body = await reader.read(content_length)
                logger.debug(f"📦 请求体: {body.decode('utf-8', errors='ignore')}")
            
            # 解析请求
            method, path, _ = request_line.split(' ', 2)
            logger.info(f"🔍 路由: {method} {path}")
            
            # 路由处理
            if method == 'OPTIONS':
                # 处理 CORS 预检请求
                response = self._handle_options()
            elif method == 'GET' and path == '/':
                response = self._handle_root()
            elif method == 'POST' and path == '/chat':
                response = await self._handle_chat(body)
            elif method == 'POST' and path == '/':
                response = await self._handle_chat(body)
            elif method == 'GET' and path == '/health':
                response = self._handle_health()
            elif method == 'GET' and path.startswith('/session/'):
                user_id = path.split('/')[-1]
                response = self._handle_get_session(user_id)
            else:
                logger.warning(f"⚠️  未找到路由: {method} {path}")
                response = self._handle_not_found(method, path)
            
            # 发送响应
            logger.info(f"📤 发送响应到 {client_addr}")
            writer.write(response.encode('utf-8'))
            await writer.drain()
            
        except Exception as e:
            logger.error(f"❌ 处理请求失败: {e}", exc_info=True)
            
            # 发送错误响应
            error_response = self._build_response(
                500,
                {'error': 'Internal Server Error', 'details': str(e)}
            )
            writer.write(error_response.encode('utf-8'))
            await writer.drain()
            
        finally:
            writer.close()
            await writer.wait_closed()
            logger.debug(f"🔌 关闭与 {client_addr} 的连接")
    
    async def _handle_chat(self, body: bytes) -> str:
        """
        处理聊天请求
        
        Args:
            body: 请求体
            
        Returns:
            HTTP 响应
        """
        try:
            logger.info("💬 处理聊天请求")
            
            # 解析 JSON
            data = json.loads(body.decode('utf-8'))
            user_id = data.get('user_id', 'anonymous')
            content = data.get('message', data.get('content', ''))
            
            logger.info(f"👤 用户: {user_id}")
            logger.info(f"📝 消息: {content}")
            
            if not content:
                logger.warning("⚠️  消息内容为空")
                return self._build_response(400, {'error': 'Message is required'})
            
            # 记录用户消息
            if user_id not in self._sessions:
                self._sessions[user_id] = []
            
            self._sessions[user_id].append({
                'role': 'user',
                'content': content,
                'timestamp': datetime.now().isoformat()
            })
            
            # 创建消息对象
            message = AdapterMessage(
                user_id=user_id,
                content=content,
                platform='http'
            )
            
            # 处理消息
            logger.info("🤖 调用代理处理消息...")
            await self.handle_message(message)
            
            # 获取响应（从会话历史中）
            response_content = self._sessions[user_id][-1]['content']
            logger.info(f"✅ 响应: {response_content}")
            
            return self._build_response(200, {
                'user_id': user_id,
                'response': response_content,
                'timestamp': datetime.now().isoformat()
            })
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON 解析失败: {e}")
            return self._build_response(400, {'error': 'Invalid JSON'})
        except Exception as e:
            logger.error(f"❌ 处理聊天请求失败: {e}", exc_info=True)
            return self._build_response(500, {'error': str(e)})
    
    def _handle_root(self) -> str:
        """
        处理根路径请求
        
        Returns:
            HTTP 响应
        """
        logger.info("🏠 处理根路径请求")
        
        return self._build_response(200, {
            'name': 'AIOS v2 HTTP API',
            'version': '2.0.0',
            'status': 'running',
            'endpoints': {
                'GET /': '获取 API 信息',
                'POST /': '发送聊天消息（同 /chat）',
                'POST /chat': '发送聊天消息',
                'GET /health': '健康检查',
                'GET /session/{user_id}': '获取用户会话历史'
            },
            'usage': {
                'chat': {
                    'method': 'POST',
                    'url': '/chat',
                    'body': {
                        'user_id': 'your_user_id (optional)',
                        'message': 'your message here'
                    }
                }
            }
        })
    
    def _handle_get_session(self, user_id: str) -> str:
        """
        获取用户会话历史
        
        Args:
            user_id: 用户 ID
            
        Returns:
            HTTP 响应
        """
        logger.info(f"📜 获取用户 {user_id} 的会话历史")
        
        if user_id not in self._sessions:
            return self._build_response(404, {
                'error': 'Session not found',
                'user_id': user_id
            })
        
        return self._build_response(200, {
            'user_id': user_id,
            'messages': self._sessions[user_id],
            'count': len(self._sessions[user_id])
        })
    
    def _handle_health(self) -> str:
        """
        处理健康检查请求
        
        Returns:
            HTTP 响应
        """
        logger.info("❤️  健康检查")
        
        return self._build_response(200, {
            'status': 'healthy',
            'platform': 'http',
            'running': self._running,
            'sessions': len(self._sessions),
            'timestamp': datetime.now().isoformat()
        })
    
    def _handle_options(self) -> str:
        """
        处理 CORS 预检请求
        
        Returns:
            HTTP 响应
        """
        logger.info("🔓 CORS 预检请求")
        
        # 返回空响应，但包含 CORS 头
        return self._build_response(200, {})
    
    def _handle_not_found(self, method: str = '', path: str = '') -> str:
        """
        处理 404 请求
        
        Args:
            method: HTTP 方法
            path: 请求路径
            
        Returns:
            HTTP 响应
        """
        logger.warning(f"❌ 404 Not Found: {method} {path}")
        
        return self._build_response(404, {
            'error': 'Not Found',
            'method': method,
            'path': path,
            'available_endpoints': [
                'GET /',
                'POST /chat',
                'POST /',
                'GET /health',
                'GET /session/{user_id}'
            ]
        })
    
    def _build_response(self, status_code: int, data: dict) -> str:
        """
        构建 HTTP 响应
        
        Args:
            status_code: 状态码
            data: 响应数据
            
        Returns:
            HTTP 响应字符串
        """
        status_messages = {
            200: 'OK',
            400: 'Bad Request',
            404: 'Not Found',
            500: 'Internal Server Error'
        }
        
        status_message = status_messages.get(status_code, 'Unknown')
        body = json.dumps(data, ensure_ascii=False)
        
        response = f"HTTP/1.1 {status_code} {status_message}\r\n"
        response += "Content-Type: application/json; charset=utf-8\r\n"
        response += f"Content-Length: {len(body.encode('utf-8'))}\r\n"
        response += "Connection: close\r\n"
        # CORS 头
        response += "Access-Control-Allow-Origin: *\r\n"
        response += "Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n"
        response += "Access-Control-Allow-Headers: Content-Type\r\n"
        response += "\r\n"
        response += body
        
        return response
    
    @property
    def platform_name(self) -> str:
        """平台名称"""
        return "http"
