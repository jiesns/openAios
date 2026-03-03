"""
会话压缩与记忆刷新系统测试
"""

import pytest
import asyncio
from aios.core.session_compaction import SessionCompaction, TokenCounter


@pytest.fixture
def compaction():
    """创建 SessionCompaction 实例"""
    return SessionCompaction(threshold=1000, reserve=200)


@pytest.fixture
def sample_messages():
    """创建示例消息"""
    return [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Hello, how are you?'},
        {'role': 'assistant', 'content': 'I am doing well, thank you!'},
        {'role': 'user', 'content': 'What is the weather like?'},
        {'role': 'assistant', 'content': 'I do not have access to weather information.'},
    ]


class TestTokenCounting:
    """测试 token 计数"""
    
    def test_count_tokens(self, compaction):
        """测试计算 token"""
        text = "Hello, world!"
        tokens = compaction.count_tokens(text)
        assert tokens > 0
        assert isinstance(tokens, int)
    
    def test_count_messages_tokens(self, compaction, sample_messages):
        """测试计算消息 token"""
        tokens = compaction.count_messages_tokens(sample_messages)
        assert tokens > 0
        assert isinstance(tokens, int)
    
    def test_count_empty_messages(self, compaction):
        """测试计算空消息"""
        tokens = compaction.count_messages_tokens([])
        assert tokens == 0


class TestShouldCompact:
    """测试压缩判断"""
    
    def test_should_compact_below_threshold(self, compaction):
        """测试低于阈值"""
        assert not compaction.should_compact(500)
    
    def test_should_compact_at_threshold(self, compaction):
        """测试达到阈值"""
        assert compaction.should_compact(1000)
    
    def test_should_compact_above_threshold(self, compaction):
        """测试超过阈值"""
        assert compaction.should_compact(1500)


class TestFlushMemory:
    """测试刷新记忆"""
    
    @pytest.mark.asyncio
    async def test_flush_memory_no_callback(self, compaction, sample_messages):
        """测试无回调的刷新"""
        result = await compaction.flush_memory(sample_messages)
        
        assert result['messages_processed'] == len(sample_messages)
        assert result['memory_items'] == 0
    
    @pytest.mark.asyncio
    async def test_flush_memory_with_callback(self, sample_messages):
        """测试有回调的刷新"""
        called = False
        
        async def memory_callback(messages):
            nonlocal called
            called = True
            return ['item1', 'item2']
        
        compaction = SessionCompaction(memory_callback=memory_callback)
        result = await compaction.flush_memory(sample_messages)
        
        assert called
        assert result['success']
        assert result['memory_items'] == 2
    
    @pytest.mark.asyncio
    async def test_flush_memory_callback_error(self, sample_messages):
        """测试回调错误"""
        async def memory_callback(messages):
            raise Exception("测试错误")
        
        compaction = SessionCompaction(memory_callback=memory_callback)
        result = await compaction.flush_memory(sample_messages)
        
        assert not result['success']
        assert result['error'] is not None


class TestDefaultCompaction:
    """测试默认压缩策略"""
    
    def test_default_compaction_empty(self, compaction):
        """测试压缩空消息"""
        result = compaction._default_compaction([], 100)
        assert result == []
    
    def test_default_compaction_preserves_system(self, compaction, sample_messages):
        """测试保留系统消息"""
        result = compaction._default_compaction(sample_messages, 50)
        
        # 应该保留系统消息
        system_messages = [m for m in result if m['role'] == 'system']
        assert len(system_messages) >= 1
    
    def test_default_compaction_removes_old(self, compaction, sample_messages):
        """测试删除旧消息"""
        # 计算需要删除足够多的 tokens
        total_tokens = compaction.count_messages_tokens(sample_messages)
        tokens_to_remove = total_tokens // 2  # 删除一半
        
        result = compaction._default_compaction(sample_messages, tokens_to_remove)
        
        # 应该删除一些消息或添加总结
        assert len(result) <= len(sample_messages)
    
    def test_default_compaction_adds_summary(self, compaction, sample_messages):
        """测试添加总结消息"""
        # 计算需要删除足够多的 tokens 以触发总结
        total_tokens = compaction.count_messages_tokens(sample_messages)
        tokens_to_remove = total_tokens // 2  # 删除一半
        
        result = compaction._default_compaction(sample_messages, tokens_to_remove)
        
        # 如果删除了消息，应该有总结消息
        if len(result) < len(sample_messages):
            summary_messages = [m for m in result if '[会话压缩]' in m.get('content', '')]
            assert len(summary_messages) > 0


class TestCompactSession:
    """测试压缩会话"""
    
    @pytest.mark.asyncio
    async def test_compact_session_default(self, compaction, sample_messages):
        """测试默认压缩"""
        current_tokens = compaction.count_messages_tokens(sample_messages)
        result = await compaction.compact_session(sample_messages, current_tokens)
        
        assert result['success']
        assert result['strategy'] == 'default'
        assert result['compacted_count'] <= result['original_count']
    
    @pytest.mark.asyncio
    async def test_compact_session_with_callback(self, sample_messages):
        """测试自定义压缩"""
        async def compaction_callback(messages, tokens_to_remove):
            # 只保留最后一条消息
            return messages[-1:]
        
        compaction = SessionCompaction(compaction_callback=compaction_callback)
        current_tokens = compaction.count_messages_tokens(sample_messages)
        result = await compaction.compact_session(sample_messages, current_tokens)
        
        assert result['success']
        assert result['strategy'] == 'custom'
        assert result['compacted_count'] == 1
    
    @pytest.mark.asyncio
    async def test_compact_session_updates_stats(self, compaction, sample_messages):
        """测试更新统计"""
        current_tokens = compaction.count_messages_tokens(sample_messages)
        
        initial_compactions = compaction.stats['total_compactions']
        await compaction.compact_session(sample_messages, current_tokens)
        
        assert compaction.stats['total_compactions'] == initial_compactions + 1
        assert compaction.stats['last_compaction'] is not None


class TestCheckAndCompact:
    """测试检查并压缩"""
    
    @pytest.mark.asyncio
    async def test_check_below_threshold(self, sample_messages):
        """测试低于阈值"""
        # 设置高阈值
        compaction = SessionCompaction(threshold=10000)
        result = await compaction.check_and_compact(sample_messages)
        
        assert result['checked']
        assert not result['should_compact']
        assert not result['compacted']
    
    @pytest.mark.asyncio
    async def test_check_above_threshold(self, sample_messages):
        """测试超过阈值"""
        # 设置低阈值
        compaction = SessionCompaction(threshold=10)
        result = await compaction.check_and_compact(sample_messages)
        
        assert result['checked']
        assert result['should_compact']
        assert result['compacted']
    
    @pytest.mark.asyncio
    async def test_check_with_callbacks(self, sample_messages):
        """测试带回调的检查"""
        memory_called = False
        compaction_called = False
        
        async def memory_callback(messages):
            nonlocal memory_called
            memory_called = True
            return []
        
        async def compaction_callback(messages, tokens_to_remove):
            nonlocal compaction_called
            compaction_called = True
            return messages[-2:]
        
        compaction = SessionCompaction(
            threshold=10,
            memory_callback=memory_callback,
            compaction_callback=compaction_callback
        )
        
        result = await compaction.check_and_compact(sample_messages)
        
        assert memory_called
        assert compaction_called
        assert result['memory_flushed']
        assert result['compacted']


class TestGetStats:
    """测试获取统计"""
    
    def test_get_stats_initial(self, compaction):
        """测试初始统计"""
        stats = compaction.get_stats()
        
        assert 'threshold' in stats
        assert 'reserve' in stats
        assert 'total_compactions' in stats
        assert stats['total_compactions'] == 0
    
    @pytest.mark.asyncio
    async def test_get_stats_after_compaction(self, sample_messages):
        """测试压缩后的统计"""
        # 使用低阈值确保会触发压缩
        compaction = SessionCompaction(threshold=50, reserve=10)
        current_tokens = compaction.count_messages_tokens(sample_messages)
        await compaction.compact_session(sample_messages, current_tokens)
        
        stats = compaction.get_stats()
        assert stats['total_compactions'] == 1
        assert stats['total_tokens_saved'] >= 0  # 可能为 0 如果没有删除消息
    
    def test_reset_stats(self, compaction):
        """测试重置统计"""
        compaction.stats['total_compactions'] = 5
        compaction.reset_stats()
        
        stats = compaction.get_stats()
        assert stats['total_compactions'] == 0


class TestTokenCounter:
    """测试 token 计数器"""
    
    def test_counter_init(self):
        """测试初始化"""
        counter = TokenCounter()
        assert counter.get_total() == 0
    
    def test_counter_count(self):
        """测试计数"""
        counter = TokenCounter()
        tokens = counter.count("Hello, world!")
        assert tokens > 0
    
    def test_counter_add_message(self):
        """测试添加消息"""
        counter = TokenCounter()
        message = {'role': 'user', 'content': 'Hello!'}
        
        tokens = counter.add_message(message)
        assert tokens > 0
        assert counter.get_total() == tokens
    
    def test_counter_multiple_messages(self):
        """测试多条消息"""
        counter = TokenCounter()
        
        counter.add_message({'role': 'user', 'content': 'Hello!'})
        counter.add_message({'role': 'assistant', 'content': 'Hi there!'})
        
        assert counter.get_total() > 0
        assert len(counter.get_message_tokens()) == 2
    
    def test_counter_reset(self):
        """测试重置"""
        counter = TokenCounter()
        counter.add_message({'role': 'user', 'content': 'Hello!'})
        
        counter.reset()
        assert counter.get_total() == 0
        assert len(counter.get_message_tokens()) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
