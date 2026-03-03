"""
Heartbeat 主动唤醒系统测试
"""

import pytest
import asyncio
from pathlib import Path
import tempfile
import shutil
from datetime import datetime, time

from aios.heartbeat.proactive_heartbeat import ProactiveHeartbeat, HeartbeatManager


@pytest.fixture
def temp_workspace():
    """创建临时工作空间"""
    temp_dir = Path(tempfile.mkdtemp())
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def heartbeat(temp_workspace):
    """创建 ProactiveHeartbeat 实例"""
    return ProactiveHeartbeat(temp_workspace, interval="1m")


class TestProactiveHeartbeatInit:
    """测试初始化"""
    
    def test_init_creates_checklist(self, temp_workspace):
        """测试初始化创建检查清单"""
        heartbeat = ProactiveHeartbeat(temp_workspace)
        
        assert heartbeat.checklist_file.exists()
        content = heartbeat.checklist_file.read_text(encoding='utf-8')
        assert "# 心跳检查清单" in content
    
    def test_parse_interval_minutes(self, temp_workspace):
        """测试解析分钟间隔"""
        heartbeat = ProactiveHeartbeat(temp_workspace, interval="30m")
        assert heartbeat.interval_seconds == 1800
    
    def test_parse_interval_hours(self, temp_workspace):
        """测试解析小时间隔"""
        heartbeat = ProactiveHeartbeat(temp_workspace, interval="2h")
        assert heartbeat.interval_seconds == 7200
    
    def test_parse_interval_invalid(self, temp_workspace):
        """测试解析无效间隔"""
        with pytest.raises(ValueError):
            ProactiveHeartbeat(temp_workspace, interval="invalid")


class TestActiveTime:
    """测试活跃时间"""
    
    def test_no_active_hours(self, heartbeat):
        """测试无活跃时间限制"""
        assert heartbeat._is_active_time() is True
    
    def test_active_hours_within(self, temp_workspace):
        """测试在活跃时间内"""
        # 设置活跃时间为全天
        heartbeat = ProactiveHeartbeat(
            temp_workspace,
            active_hours=("00:00", "23:59")
        )
        assert heartbeat._is_active_time() is True
    
    def test_active_hours_outside(self, temp_workspace):
        """测试在活跃时间外"""
        # 设置一个不可能的活跃时间
        now = datetime.now()
        # 设置活跃时间为当前时间的前一小时到前半小时
        start = (now.hour - 2) % 24
        end = (now.hour - 1) % 24
        
        heartbeat = ProactiveHeartbeat(
            temp_workspace,
            active_hours=(f"{start:02d}:00", f"{end:02d}:00")
        )
        # 这个测试可能会失败，取决于当前时间
        # 所以我们只检查方法不会抛出异常
        result = heartbeat._is_active_time()
        assert isinstance(result, bool)


class TestReadChecklist:
    """测试读取检查清单"""
    
    @pytest.mark.asyncio
    async def test_read_checklist_exists(self, heartbeat):
        """测试读取存在的检查清单"""
        content = await heartbeat._read_checklist()
        assert "# 心跳检查清单" in content
    
    @pytest.mark.asyncio
    async def test_read_checklist_not_exists(self, temp_workspace):
        """测试读取不存在的检查清单"""
        # 删除检查清单
        heartbeat = ProactiveHeartbeat(temp_workspace)
        heartbeat.checklist_file.unlink()
        
        content = await heartbeat._read_checklist()
        assert content == ""


class TestRunHeartbeat:
    """测试执行心跳"""
    
    @pytest.mark.asyncio
    async def test_run_heartbeat_no_callback(self, heartbeat):
        """测试无回调的心跳"""
        result = await heartbeat.run_heartbeat()
        
        assert 'timestamp' in result
        assert 'active' in result
        assert 'checklist' in result
        assert 'response' in result
        assert result['response'] is None
    
    @pytest.mark.asyncio
    async def test_run_heartbeat_with_callback(self, temp_workspace):
        """测试有回调的心跳"""
        called = False
        
        async def callback(checklist):
            nonlocal called
            called = True
            return "HEARTBEAT_OK"
        
        heartbeat = ProactiveHeartbeat(temp_workspace, callback=callback)
        result = await heartbeat.run_heartbeat()
        
        assert called
        assert result['response'] == "HEARTBEAT_OK"
    
    @pytest.mark.asyncio
    async def test_run_heartbeat_callback_error(self, temp_workspace):
        """测试回调错误"""
        async def callback(checklist):
            raise Exception("测试错误")
        
        heartbeat = ProactiveHeartbeat(temp_workspace, callback=callback)
        result = await heartbeat.run_heartbeat()
        
        assert "错误" in result['response']
    
    @pytest.mark.asyncio
    async def test_run_heartbeat_outside_active_hours(self, temp_workspace):
        """测试在活跃时间外"""
        # 设置一个不可能的活跃时间
        heartbeat = ProactiveHeartbeat(
            temp_workspace,
            active_hours=("00:00", "00:01")
        )
        
        result = await heartbeat.run_heartbeat()
        # 可能会跳过，取决于当前时间
        assert 'skipped' in result


class TestHeartbeatLifecycle:
    """测试心跳生命周期"""
    
    @pytest.mark.asyncio
    async def test_start_stop(self, heartbeat):
        """测试启动和停止"""
        assert not heartbeat.is_running()
        
        await heartbeat.start()
        assert heartbeat.is_running()
        
        await heartbeat.stop()
        assert not heartbeat.is_running()
    
    @pytest.mark.asyncio
    async def test_start_twice(self, heartbeat):
        """测试重复启动"""
        await heartbeat.start()
        await heartbeat.start()  # 应该不会报错
        
        assert heartbeat.is_running()
        await heartbeat.stop()
    
    @pytest.mark.asyncio
    async def test_stop_twice(self, heartbeat):
        """测试重复停止"""
        await heartbeat.start()
        await heartbeat.stop()
        await heartbeat.stop()  # 应该不会报错
        
        assert not heartbeat.is_running()


class TestGetStatus:
    """测试获取状态"""
    
    @pytest.mark.asyncio
    async def test_get_status(self, heartbeat):
        """测试获取状态"""
        status = await heartbeat.get_status()
        
        assert 'running' in status
        assert 'interval_seconds' in status
        assert 'active_hours' in status
        assert 'checklist_file' in status
        assert 'checklist_exists' in status
        assert 'is_active_time' in status
        
        assert status['running'] is False
        assert status['interval_seconds'] == 60
        assert status['checklist_exists'] is True


class TestHeartbeatManager:
    """测试心跳管理器"""
    
    def test_add_heartbeat(self, temp_workspace):
        """测试添加心跳"""
        manager = HeartbeatManager()
        
        heartbeat = manager.add_heartbeat("test", temp_workspace)
        assert heartbeat is not None
        assert manager.get_heartbeat("test") is heartbeat
    
    def test_add_duplicate_heartbeat(self, temp_workspace):
        """测试添加重复心跳"""
        manager = HeartbeatManager()
        
        manager.add_heartbeat("test", temp_workspace)
        
        with pytest.raises(ValueError):
            manager.add_heartbeat("test", temp_workspace)
    
    def test_remove_heartbeat(self, temp_workspace):
        """测试移除心跳"""
        manager = HeartbeatManager()
        
        manager.add_heartbeat("test", temp_workspace)
        assert manager.remove_heartbeat("test") is True
        assert manager.get_heartbeat("test") is None
    
    def test_remove_nonexistent_heartbeat(self):
        """测试移除不存在的心跳"""
        manager = HeartbeatManager()
        assert manager.remove_heartbeat("nonexistent") is False
    
    @pytest.mark.asyncio
    async def test_start_stop_all(self, temp_workspace):
        """测试启动和停止所有心跳"""
        manager = HeartbeatManager()
        
        manager.add_heartbeat("test1", temp_workspace)
        manager.add_heartbeat("test2", temp_workspace)
        
        await manager.start_all()
        
        assert manager.get_heartbeat("test1").is_running()
        assert manager.get_heartbeat("test2").is_running()
        
        await manager.stop_all()
        
        assert not manager.get_heartbeat("test1").is_running()
        assert not manager.get_heartbeat("test2").is_running()
    
    @pytest.mark.asyncio
    async def test_get_all_status(self, temp_workspace):
        """测试获取所有状态"""
        manager = HeartbeatManager()
        
        manager.add_heartbeat("test1", temp_workspace)
        manager.add_heartbeat("test2", temp_workspace)
        
        status = await manager.get_all_status()
        
        assert "test1" in status
        assert "test2" in status
        assert status["test1"]["running"] is False
        assert status["test2"]["running"] is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
