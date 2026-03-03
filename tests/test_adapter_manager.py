"""
测试适配器管理器

测试适配器管理器的注册、启动、停止和路由功能。
"""

import pytest
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock

# 添加 src 到路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.adapters.base import BaseAdapter, AdapterMessage
from aios.adapters.manager import AdapterManager


# ============================================================================
# 测试用适配器
# ============================================================================

class MockAdapter(BaseAdapter):
    """模拟适配器"""
    
    def __init__(self, platform: str, agent_callback, **kwargs):
        self._platform = platform  # 在调用 super().__init__ 之前设置
        self.start_called = False
        self.stop_called = False
        super().__init__(agent_callback, **kwargs)
    
    @property
    def platform_name(self) -> str:
        return self._platform
    
    async def start(self) -> None:
        self.start_called = True
        self._running = True
    
    async def stop(self) -> None:
        self.stop_called = True
        self._running = False
    
    async def send_message(self, user_id: str, content: str, **kwargs) -> bool:
        return True


# ============================================================================
# 测试适配器管理器
# ============================================================================

@pytest.mark.asyncio
async def test_manager_init():
    """测试管理器初始化"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    assert manager.agent_callback == callback
    assert len(manager.adapters) == 0
    assert not manager.is_running()
    
    print("✅ 管理器初始化测试通过")


@pytest.mark.asyncio
async def test_register_adapter():
    """测试注册适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册适配器
    adapter1 = MockAdapter("platform1", callback)
    adapter2 = MockAdapter("platform2", callback)
    
    manager.register_adapter(adapter1)
    manager.register_adapter(adapter2)
    
    assert len(manager.adapters) == 2
    assert "platform1" in manager.list_adapters()
    assert "platform2" in manager.list_adapters()
    
    print("✅ 注册适配器测试通过")


@pytest.mark.asyncio
async def test_unregister_adapter():
    """测试注销适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册适配器
    adapter = MockAdapter("platform1", callback)
    manager.register_adapter(adapter)
    
    # 注销适配器
    result = manager.unregister_adapter("platform1")
    
    assert result
    assert len(manager.adapters) == 0
    
    # 尝试注销不存在的适配器
    result = manager.unregister_adapter("nonexistent")
    assert not result
    
    print("✅ 注销适配器测试通过")


@pytest.mark.asyncio
async def test_unregister_running_adapter():
    """测试注销运行中的适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册并启动适配器
    adapter = MockAdapter("platform1", callback)
    manager.register_adapter(adapter)
    await adapter.start()
    
    # 尝试注销运行中的适配器（应该失败）
    result = manager.unregister_adapter("platform1")
    
    assert not result
    assert "platform1" in manager.list_adapters()
    
    print("✅ 注销运行中适配器测试通过")


@pytest.mark.asyncio
async def test_get_adapter():
    """测试获取适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册适配器
    adapter = MockAdapter("platform1", callback)
    manager.register_adapter(adapter)
    
    # 获取适配器
    retrieved = manager.get_adapter("platform1")
    assert retrieved == adapter
    
    # 获取不存在的适配器
    none_adapter = manager.get_adapter("nonexistent")
    assert none_adapter is None
    
    print("✅ 获取适配器测试通过")


@pytest.mark.asyncio
async def test_start_all_adapters():
    """测试启动所有适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册多个适配器
    adapter1 = MockAdapter("platform1", callback)
    adapter2 = MockAdapter("platform2", callback)
    adapter3 = MockAdapter("platform3", callback)
    
    manager.register_adapter(adapter1)
    manager.register_adapter(adapter2)
    manager.register_adapter(adapter3)
    
    # 启动所有适配器
    results = await manager.start_all()
    
    assert manager.is_running()
    assert len(results) == 3
    assert all(results.values())
    assert adapter1.start_called
    assert adapter2.start_called
    assert adapter3.start_called
    
    print("✅ 启动所有适配器测试通过")


@pytest.mark.asyncio
async def test_stop_all_adapters():
    """测试停止所有适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册并启动适配器
    adapter1 = MockAdapter("platform1", callback)
    adapter2 = MockAdapter("platform2", callback)
    
    manager.register_adapter(adapter1)
    manager.register_adapter(adapter2)
    
    await manager.start_all()
    
    # 停止所有适配器
    results = await manager.stop_all()
    
    assert not manager.is_running()
    assert len(results) == 2
    assert all(results.values())
    assert adapter1.stop_called
    assert adapter2.stop_called
    
    print("✅ 停止所有适配器测试通过")


@pytest.mark.asyncio
async def test_start_single_adapter():
    """测试启动单个适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册适配器
    adapter = MockAdapter("platform1", callback)
    manager.register_adapter(adapter)
    
    # 启动单个适配器
    result = await manager.start_adapter("platform1")
    
    assert result
    assert adapter.start_called
    assert adapter.is_running()
    
    print("✅ 启动单个适配器测试通过")


@pytest.mark.asyncio
async def test_stop_single_adapter():
    """测试停止单个适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册并启动适配器
    adapter = MockAdapter("platform1", callback)
    manager.register_adapter(adapter)
    await adapter.start()
    
    # 停止单个适配器
    result = await manager.stop_adapter("platform1")
    
    assert result
    assert adapter.stop_called
    assert not adapter.is_running()
    
    print("✅ 停止单个适配器测试通过")


@pytest.mark.asyncio
async def test_start_nonexistent_adapter():
    """测试启动不存在的适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 尝试启动不存在的适配器
    result = await manager.start_adapter("nonexistent")
    
    assert not result
    
    print("✅ 启动不存在适配器测试通过")


@pytest.mark.asyncio
async def test_get_status():
    """测试获取状态"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册适配器
    adapter1 = MockAdapter("platform1", callback, param1="value1")
    adapter2 = MockAdapter("platform2", callback, param2="value2")
    
    manager.register_adapter(adapter1)
    manager.register_adapter(adapter2)
    
    # 启动一个适配器
    await adapter1.start()
    
    # 获取状态
    status = manager.get_status()
    
    assert status["adapter_count"] == 2
    assert "platform1" in status["adapters"]
    assert "platform2" in status["adapters"]
    assert status["adapters"]["platform1"]["running"]
    assert not status["adapters"]["platform2"]["running"]
    
    print("✅ 获取状态测试通过")


@pytest.mark.asyncio
async def test_replace_adapter():
    """测试替换适配器"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册第一个适配器
    adapter1 = MockAdapter("platform1", callback)
    manager.register_adapter(adapter1)
    
    # 注册同名适配器（应该替换）
    adapter2 = MockAdapter("platform1", callback)
    manager.register_adapter(adapter2)
    
    # 验证
    assert len(manager.adapters) == 1
    assert manager.get_adapter("platform1") == adapter2
    
    print("✅ 替换适配器测试通过")


@pytest.mark.asyncio
async def test_concurrent_operations():
    """测试并发操作"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 注册多个适配器
    adapters = [MockAdapter(f"platform{i}", callback) for i in range(5)]
    for adapter in adapters:
        manager.register_adapter(adapter)
    
    # 并发启动
    results = await manager.start_all()
    assert all(results.values())
    assert all(a.is_running() for a in adapters)
    
    # 并发停止
    results = await manager.stop_all()
    assert all(results.values())
    assert all(not a.is_running() for a in adapters)
    
    print("✅ 并发操作测试通过")


@pytest.mark.asyncio
async def test_partial_failure():
    """测试部分失败场景"""
    callback = AsyncMock()
    manager = AdapterManager(callback)
    
    # 创建一个会失败的适配器
    class FailingAdapter(MockAdapter):
        async def start(self):
            raise Exception("Start failed")
    
    # 注册正常和失败的适配器
    adapter1 = MockAdapter("platform1", callback)
    adapter2 = FailingAdapter("platform2", callback)
    adapter3 = MockAdapter("platform3", callback)
    
    manager.register_adapter(adapter1)
    manager.register_adapter(adapter2)
    manager.register_adapter(adapter3)
    
    # 启动所有适配器
    results = await manager.start_all()
    
    # 验证部分成功
    assert results["platform1"]
    assert not results["platform2"]
    assert results["platform3"]
    
    print("✅ 部分失败测试通过")


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("测试适配器管理器")
    print("="*60 + "\n")
    
    # 运行测试
    asyncio.run(test_manager_init())
    asyncio.run(test_register_adapter())
    asyncio.run(test_unregister_adapter())
    asyncio.run(test_unregister_running_adapter())
    asyncio.run(test_get_adapter())
    asyncio.run(test_start_all_adapters())
    asyncio.run(test_stop_all_adapters())
    asyncio.run(test_start_single_adapter())
    asyncio.run(test_stop_single_adapter())
    asyncio.run(test_start_nonexistent_adapter())
    asyncio.run(test_get_status())
    asyncio.run(test_replace_adapter())
    asyncio.run(test_concurrent_operations())
    asyncio.run(test_partial_failure())
    
    print("\n" + "="*60)
    print("🎉 所有适配器管理器测试通过！")
    print("="*60)


if __name__ == "__main__":
    main()
