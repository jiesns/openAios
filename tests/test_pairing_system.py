"""配对系统单元测试"""

import asyncio
import pytest
from pathlib import Path
from datetime import datetime, timedelta

from aios.pairing import PairingSystem, PairingMiddleware, MessageTemplates
from aios.pairing.code_generator import PairingCodeGenerator
from aios.pairing.whitelist import WhitelistManager
from aios.pairing.request_store import PairingRequestStore


class TestPairingCodeGenerator:
    """配对码生成器测试"""
    
    def test_generate_code_format(self):
        """测试配对码格式"""
        code = PairingCodeGenerator.generate()
        
        # 长度为 6
        assert len(code) == 6
        
        # 只包含允许的字符
        for char in code:
            assert char in PairingCodeGenerator.CHARSET
        
        # 不包含易混淆字符
        assert '0' not in code
        assert 'O' not in code
        assert 'I' not in code
        assert '1' not in code
    
    def test_generate_unique(self):
        """测试生成唯一配对码"""
        existing = {"ABC123", "XYZ789"}
        
        # 生成新码
        code = PairingCodeGenerator.generate_unique(existing)
        
        # 应该不在现有集合中
        assert code not in existing
    
    def test_is_unique(self):
        """测试唯一性检查"""
        existing = {"ABC123", "XYZ789"}
        
        assert PairingCodeGenerator.is_unique("NEW123", existing)
        assert not PairingCodeGenerator.is_unique("ABC123", existing)


class TestWhitelistManager:
    """白名单管理器测试"""
    
    @pytest.fixture
    def temp_storage(self, tmp_path):
        """临时存储路径"""
        return tmp_path / "whitelist.json"
    
    @pytest.fixture
    def manager(self, temp_storage):
        """白名单管理器实例"""
        return WhitelistManager(temp_storage)
    
    @pytest.mark.asyncio
    async def test_load_empty(self, manager):
        """测试加载空白名单"""
        whitelist = await manager.load()
        assert whitelist == {}
    
    @pytest.mark.asyncio
    async def test_save_and_load(self, manager):
        """测试保存和加载"""
        whitelist = {
            "telegram": ["user1", "user2"],
            "discord": ["user3"]
        }
        
        # 保存
        success = await manager.save(whitelist)
        assert success
        
        # 加载
        loaded = await manager.load()
        assert loaded == whitelist
    
    def test_is_whitelisted(self, manager):
        """测试白名单检查"""
        whitelist = {
            "telegram": ["user1", "user2"],
            "discord": ["user3"]
        }
        
        assert manager.is_whitelisted("user1", "telegram", whitelist)
        assert manager.is_whitelisted("user3", "discord", whitelist)
        assert not manager.is_whitelisted("user4", "telegram", whitelist)
        assert not manager.is_whitelisted("user1", "discord", whitelist)
    
    def test_add_user(self, manager):
        """测试添加用户"""
        whitelist = {}
        
        # 添加到新通道
        whitelist = manager.add_user("user1", "telegram", whitelist)
        assert "telegram" in whitelist
        assert "user1" in whitelist["telegram"]
        
        # 添加到现有通道
        whitelist = manager.add_user("user2", "telegram", whitelist)
        assert len(whitelist["telegram"]) == 2
        
        # 重复添加
        whitelist = manager.add_user("user1", "telegram", whitelist)
        assert len(whitelist["telegram"]) == 2
    
    def test_remove_user(self, manager):
        """测试移除用户"""
        whitelist = {
            "telegram": ["user1", "user2"]
        }
        
        # 移除存在的用户
        whitelist = manager.remove_user("user1", "telegram", whitelist)
        assert "user1" not in whitelist["telegram"]
        assert "user2" in whitelist["telegram"]
        
        # 移除不存在的用户
        whitelist = manager.remove_user("user3", "telegram", whitelist)
        assert len(whitelist["telegram"]) == 1


class TestPairingRequestStore:
    """配对请求存储测试"""
    
    @pytest.fixture
    def temp_storage(self, tmp_path):
        """临时存储路径"""
        return tmp_path / "requests.json"
    
    @pytest.fixture
    def store(self, temp_storage):
        """配对请求存储实例"""
        return PairingRequestStore(temp_storage)
    
    @pytest.mark.asyncio
    async def test_load_empty(self, store):
        """测试加载空请求"""
        requests = await store.load()
        assert requests == {}
    
    @pytest.mark.asyncio
    async def test_save_and_load(self, store):
        """测试保存和加载"""
        requests = {
            "ABC123": {
                "user_id": "user1",
                "channel": "telegram",
                "created_at": datetime.now().isoformat(),
                "metadata": {}
            }
        }
        
        # 保存
        success = await store.save(requests)
        assert success
        
        # 加载
        loaded = await store.load()
        assert "ABC123" in loaded
    
    def test_add_request(self, store):
        """测试添加请求"""
        requests = {}
        created_at = datetime.now()
        
        requests = store.add_request(
            code="ABC123",
            user_id="user1",
            channel="telegram",
            created_at=created_at,
            metadata={"test": "data"},
            requests=requests
        )
        
        assert "ABC123" in requests
        assert requests["ABC123"]["user_id"] == "user1"
    
    def test_find_by_code(self, store):
        """测试通过配对码查找"""
        requests = {
            "ABC123": {
                "user_id": "user1",
                "channel": "telegram",
                "created_at": datetime.now().isoformat(),
                "metadata": {}
            }
        }
        
        result = store.find_by_code("ABC123", requests)
        assert result is not None
        assert result["user_id"] == "user1"
        
        result = store.find_by_code("XYZ789", requests)
        assert result is None
    
    def test_find_by_user(self, store):
        """测试通过用户 ID 查找"""
        requests = {
            "ABC123": {
                "user_id": "user1",
                "channel": "telegram",
                "created_at": datetime.now().isoformat(),
                "metadata": {}
            }
        }
        
        result = store.find_by_user("user1", "telegram", requests)
        assert result is not None
        code, data = result
        assert code == "ABC123"
        
        result = store.find_by_user("user2", "telegram", requests)
        assert result is None
    
    def test_cleanup_expired(self, store):
        """测试清理过期请求"""
        now = datetime.now()
        old_time = now - timedelta(hours=25)
        
        requests = {
            "ABC123": {
                "user_id": "user1",
                "channel": "telegram",
                "created_at": old_time.isoformat(),
                "metadata": {}
            },
            "XYZ789": {
                "user_id": "user2",
                "channel": "telegram",
                "created_at": now.isoformat(),
                "metadata": {}
            }
        }
        
        cleaned = store.cleanup_expired(requests, expiry_hours=24)
        
        # 过期的应该被删除
        assert "ABC123" not in cleaned
        # 未过期的应该保留
        assert "XYZ789" in cleaned


class TestMessageTemplates:
    """消息模板测试"""
    
    def test_chinese_templates(self):
        """测试中文模板"""
        templates = MessageTemplates(language="zh")
        
        # 配对请求消息
        msg = templates.get_pairing_request_message("ABC123")
        assert "ABC123" in msg
        assert "配对码" in msg
        
        # 配对等待消息
        msg = templates.get_pairing_pending_message("ABC123")
        assert "ABC123" in msg
        assert "等待" in msg
        
        # 批准消息
        msg = templates.get_approval_message()
        assert "批准" in msg or "欢迎" in msg
        
        # 拒绝消息
        msg = templates.get_rejection_message()
        assert "拒绝" in msg
        
        # 关闭模式消息
        msg = templates.get_closed_message()
        assert "关闭" in msg or "白名单" in msg
    
    def test_english_templates(self):
        """测试英文模板"""
        templates = MessageTemplates(language="en")
        
        # 配对请求消息
        msg = templates.get_pairing_request_message("ABC123")
        assert "ABC123" in msg
        assert "pairing code" in msg.lower()
        
        # 批准消息
        msg = templates.get_approval_message()
        assert "approved" in msg.lower()
    
    def test_custom_templates(self):
        """测试自定义模板"""
        custom = {
            "approval": "Custom approval message"
        }
        templates = MessageTemplates(language="zh", custom_templates=custom)
        
        msg = templates.get_approval_message()
        assert msg == "Custom approval message"


class TestPairingSystem:
    """配对系统测试"""
    
    @pytest.fixture
    def temp_storage(self, tmp_path):
        """临时存储路径"""
        return tmp_path / "pairing"
    
    @pytest.fixture
    async def system(self, temp_storage):
        """配对系统实例"""
        sys = PairingSystem(
            storage_path=temp_storage,
            default_policy="pairing",
            code_expiry_hours=24
        )
        await sys.initialize()
        return sys
    
    @pytest.mark.asyncio
    async def test_check_access_open_policy(self, system):
        """测试 Open 策略"""
        system.set_policy("telegram", "open")
        
        has_access, code = await system.check_access("user1", "telegram")
        assert has_access
        assert code is None
    
    @pytest.mark.asyncio
    async def test_check_access_closed_policy(self, system):
        """测试 Closed 策略"""
        system.set_policy("telegram", "closed")
        
        has_access, code = await system.check_access("user1", "telegram")
        assert not has_access
        assert code is None
    
    @pytest.mark.asyncio
    async def test_create_pairing_request(self, system):
        """测试创建配对请求"""
        code = await system.create_pairing_request(
            user_id="user1",
            channel="telegram",
            metadata={"test": "data"}
        )
        
        assert len(code) == 6
        
        # 再次创建应该返回相同的码
        code2 = await system.create_pairing_request(
            user_id="user1",
            channel="telegram"
        )
        assert code == code2
    
    @pytest.mark.asyncio
    async def test_approve_pairing(self, system):
        """测试批准配对"""
        # 创建请求
        code = await system.create_pairing_request("user1", "telegram")
        
        # 批准
        success = await system.approve_pairing(code)
        assert success
        
        # 检查访问权限
        has_access, _ = await system.check_access("user1", "telegram")
        assert has_access
    
    @pytest.mark.asyncio
    async def test_reject_pairing(self, system):
        """测试拒绝配对"""
        # 创建请求
        code = await system.create_pairing_request("user1", "telegram")
        
        # 拒绝
        success = await system.reject_pairing(code)
        assert success
        
        # 检查访问权限（应该没有）
        has_access, _ = await system.check_access("user1", "telegram")
        assert not has_access
    
    @pytest.mark.asyncio
    async def test_list_pending_requests(self, system):
        """测试列出待审批请求"""
        # 创建多个请求
        await system.create_pairing_request("user1", "telegram")
        await system.create_pairing_request("user2", "discord")
        
        # 列出所有请求
        all_requests = await system.list_pending_requests()
        assert len(all_requests) == 2
        
        # 按通道过滤
        telegram_requests = await system.list_pending_requests(channel="telegram")
        assert len(telegram_requests) == 1
        assert telegram_requests[0]["channel"] == "telegram"
    
    @pytest.mark.asyncio
    async def test_remove_from_whitelist(self, system):
        """测试从白名单移除"""
        # 先批准一个用户
        code = await system.create_pairing_request("user1", "telegram")
        await system.approve_pairing(code)
        
        # 移除
        success = await system.remove_from_whitelist("user1", "telegram")
        assert success
        
        # 检查访问权限（应该没有）
        has_access, _ = await system.check_access("user1", "telegram")
        assert not has_access


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
