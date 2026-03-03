"""
适配器系统测试
"""

import pytest
import asyncio
from datetime import datetime

from aios.adapters import BaseAdapter, AdapterMessage, AdapterManager
from aios.adapters.http_adapter import HTTPAdapter


class MockAdapter(BaseAdapter):
    """模拟适配器用于测试"""
    
    def __init__(self, agent_callback, platform="mock"):
        super().__init__(agent_callback)
        self.sent_messages = []
        self._platform = platform
    
    async def start(self) -> None:
        self._running = True
    
    async def stop(self) -> None:
        self._running = False
    
    async def send_message(self, user_id: str, content: str, **kwargs) -> bool:
        self.sent_messages.append((user_id, content))
        return True
    
    @property
    def platform_name(self) -> str:
        return self._platform


class TestAdapterMessage:
    """测试 AdapterMessage"""
    
    def test_init(self):
        """测试初始化"""
        message = AdapterMessage(
            user_id="user123",
            content="Hello",
            platform="test"
        )
        
        assert message.user_id == "user123"
        assert message.content == "Hello"
        assert message.platform == "test"
        assert message.timestamp is not None
    
    def test_to_dict(self):
        """测试转换为字典"""
        message = AdapterMessage(
            user_id="user123",
            content="Hello",
            platform="test",
            channel_id="channel456"
        )
        
        data = message.to_dict()
        assert data['user_id'] == "user123"
        assert data['content'] == "Hello"
        assert data['platform'] == "test"
        assert data['channel_id'] == "channel456"


class TestBaseAdapter:
    """测试 BaseAdapter"""
    
    @pytest.mark.asyncio
    async def test_handle_message(self):
        """测试消息处理"""
        async def agent_callback(user_id, content, platform):
            return f"Echo: {content}"
        
        adapter = MockAdapter(agent_callback)
        await adapter.start()
        
        message = AdapterMessage(
            user_id="user123",
            content="Hello",
            platform="mock"
        )
        
        await adapter.handle_message(message)
        
        # 验证消息已发送
        assert len(adapter.sent_messages) == 1
        assert adapter.sent_messages[0] == ("user123", "Echo: Hello")
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """测试启动和停止"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        adapter = MockAdapter(agent_callback)
        
        assert not adapter.is_running()
        
        await adapter.start()
        assert adapter.is_running()
        
        await adapter.stop()
        assert not adapter.is_running()


class TestAdapterManager:
    """测试 AdapterManager"""
    
    @pytest.mark.asyncio
    async def test_register_adapter(self):
        """测试注册适配器"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        manager = AdapterManager(agent_callback)
        adapter = MockAdapter(agent_callback)
        
        manager.register_adapter(adapter)
        
        assert "mock" in manager.adapters
        assert manager.get_adapter("mock") == adapter
    
    @pytest.mark.asyncio
    async def test_unregister_adapter(self):
        """测试注销适配器"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        manager = AdapterManager(agent_callback)
        adapter = MockAdapter(agent_callback)
        
        manager.register_adapter(adapter)
        manager.unregister_adapter("mock")
        
        assert "mock" not in manager.adapters
    
    @pytest.mark.asyncio
    async def test_start_stop_all(self):
        """测试启动和停止所有适配器"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        manager = AdapterManager(agent_callback)
        
        # 注册多个适配器（使用不同的平台名称）
        adapter1 = MockAdapter(agent_callback, platform="mock1")
        adapter2 = MockAdapter(agent_callback, platform="mock2")
        
        manager.register_adapter(adapter1)
        manager.register_adapter(adapter2)
        
        # 启动所有
        await manager.start_all()
        
        assert manager.is_running()
        assert adapter1.is_running()
        assert adapter2.is_running()
        
        # 停止所有
        await manager.stop_all()
        
        assert not manager.is_running()
        assert not adapter1.is_running()
        assert not adapter2.is_running()
    
    @pytest.mark.asyncio
    async def test_list_adapters(self):
        """测试列出适配器"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        manager = AdapterManager(agent_callback)
        adapter = MockAdapter(agent_callback)
        
        manager.register_adapter(adapter)
        await adapter.start()
        
        adapters = manager.list_adapters()
        
        assert "mock" in adapters
        assert adapters["mock"] is True


class TestHTTPAdapter:
    """测试 HTTPAdapter"""
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """测试启动和停止"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        adapter = HTTPAdapter(agent_callback, port=18080)
        
        await adapter.start()
        assert adapter.is_running()
        
        await adapter.stop()
        assert not adapter.is_running()
    
    @pytest.mark.asyncio
    async def test_send_message(self):
        """测试发送消息"""
        async def agent_callback(user_id, content, platform):
            return "response"
        
        adapter = HTTPAdapter(agent_callback)
        
        result = await adapter.send_message("user123", "Hello")
        
        assert result is True
        assert "user123" in adapter._sessions
        assert len(adapter._sessions["user123"]) == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
