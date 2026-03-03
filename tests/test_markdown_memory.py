"""
Markdown 记忆层测试
"""

import pytest
import asyncio
from pathlib import Path
import tempfile
import shutil
from datetime import datetime, timedelta

from aios.memory.markdown_memory import MarkdownMemory


@pytest.fixture
def temp_workspace():
    """创建临时工作空间"""
    temp_dir = Path(tempfile.mkdtemp())
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def memory(temp_workspace):
    """创建 MarkdownMemory 实例"""
    return MarkdownMemory(temp_workspace)


class TestMarkdownMemoryInit:
    """测试初始化"""
    
    def test_init_creates_directories(self, temp_workspace):
        """测试初始化创建目录"""
        memory = MarkdownMemory(temp_workspace)
        
        assert memory.memory_file.exists()
        assert memory.daily_dir.exists()
        assert memory.memory_file.name == "MEMORY.md"
    
    def test_init_creates_memory_file(self, temp_workspace):
        """测试初始化创建 MEMORY.md"""
        memory = MarkdownMemory(temp_workspace)
        
        content = memory.memory_file.read_text(encoding='utf-8')
        assert "# 长期记忆" in content
        assert "## 重要信息" in content
        assert "## 偏好设置" in content


class TestLoadRecent:
    """测试加载最近记忆"""
    
    @pytest.mark.asyncio
    async def test_load_recent_includes_long_term(self, memory):
        """测试加载包含长期记忆"""
        result = await memory.load_recent(days=1)
        
        assert "# 长期记忆" in result
        assert "## 重要信息" in result
    
    @pytest.mark.asyncio
    async def test_load_recent_includes_today(self, memory):
        """测试加载包含今天的日志"""
        # 创建今天的日志
        await memory.append_daily("测试内容", "对话记录")
        
        result = await memory.load_recent(days=1)
        today = datetime.now().strftime("%Y年%m月%d日")
        
        assert today in result
        assert "测试内容" in result
    
    @pytest.mark.asyncio
    async def test_load_recent_multiple_days(self, memory):
        """测试加载多天日志"""
        # 创建今天和昨天的日志
        await memory.append_daily("今天的内容", "对话记录")
        
        # 手动创建昨天的日志
        yesterday = datetime.now() - timedelta(days=1)
        yesterday_file = memory._get_daily_file(yesterday)
        memory._create_daily_file(yesterday)
        
        result = await memory.load_recent(days=2)
        
        assert "今天的内容" in result
        assert yesterday.strftime("%Y年%m月%d日") in result


class TestAppendDaily:
    """测试追加每日日志"""
    
    @pytest.mark.asyncio
    async def test_append_daily_creates_file(self, memory):
        """测试追加创建文件"""
        await memory.append_daily("测试内容", "对话记录")
        
        daily_file = memory._get_daily_file()
        assert daily_file.exists()
    
    @pytest.mark.asyncio
    async def test_append_daily_adds_content(self, memory):
        """测试追加添加内容"""
        await memory.append_daily("第一条内容", "对话记录")
        await memory.append_daily("第二条内容", "对话记录")
        
        daily_file = memory._get_daily_file()
        content = daily_file.read_text(encoding='utf-8')
        
        assert "第一条内容" in content
        assert "第二条内容" in content
    
    @pytest.mark.asyncio
    async def test_append_daily_different_sections(self, memory):
        """测试追加到不同章节"""
        await memory.append_daily("对话内容", "对话记录")
        await memory.append_daily("重要事件", "重要事件")
        
        daily_file = memory._get_daily_file()
        content = daily_file.read_text(encoding='utf-8')
        
        assert "## 对话记录" in content
        assert "对话内容" in content
        assert "## 重要事件" in content
        assert "重要事件" in content


class TestUpdateLongTerm:
    """测试更新长期记忆"""
    
    @pytest.mark.asyncio
    async def test_update_long_term_adds_content(self, memory):
        """测试更新添加内容"""
        await memory.update_long_term("重要信息内容", "重要信息")
        
        content = memory.memory_file.read_text(encoding='utf-8')
        assert "重要信息内容" in content
    
    @pytest.mark.asyncio
    async def test_update_long_term_replaces_section(self, memory):
        """测试更新替换章节"""
        await memory.update_long_term("第一次更新", "重要信息")
        await memory.update_long_term("第二次更新", "重要信息")
        
        content = memory.memory_file.read_text(encoding='utf-8')
        assert "第二次更新" in content
        # 第一次的内容应该被替换
        assert content.count("## 重要信息") == 1
    
    @pytest.mark.asyncio
    async def test_update_long_term_updates_timestamp(self, memory):
        """测试更新时间戳"""
        await memory.update_long_term("测试内容", "重要信息")
        
        content = memory.memory_file.read_text(encoding='utf-8')
        assert "*最后更新:" in content


class TestSearch:
    """测试搜索功能"""
    
    @pytest.mark.asyncio
    async def test_search_in_long_term(self, memory):
        """测试在长期记忆中搜索"""
        await memory.update_long_term("Python 编程语言", "学到的知识")
        
        results = await memory.search("Python")
        assert len(results) > 0
        assert any("Python" in r for r in results)
    
    @pytest.mark.asyncio
    async def test_search_in_daily(self, memory):
        """测试在每日日志中搜索"""
        await memory.append_daily("学习了 JavaScript", "学习内容")
        
        results = await memory.search("JavaScript")
        assert len(results) > 0
        assert any("JavaScript" in r for r in results)
    
    @pytest.mark.asyncio
    async def test_search_case_insensitive(self, memory):
        """测试搜索不区分大小写"""
        await memory.update_long_term("Python 编程", "学到的知识")
        
        results = await memory.search("python")
        assert len(results) > 0
    
    @pytest.mark.asyncio
    async def test_search_no_results(self, memory):
        """测试搜索无结果"""
        results = await memory.search("不存在的内容")
        assert len(results) == 0


class TestGetStats:
    """测试统计信息"""
    
    @pytest.mark.asyncio
    async def test_get_stats_initial(self, memory):
        """测试初始统计信息"""
        stats = await memory.get_stats()
        
        assert 'long_term_size' in stats
        assert 'daily_logs_count' in stats
        assert 'total_size' in stats
        assert stats['long_term_size'] > 0
        assert stats['daily_logs_count'] == 0
    
    @pytest.mark.asyncio
    async def test_get_stats_with_daily_logs(self, memory):
        """测试有每日日志的统计"""
        await memory.append_daily("测试内容", "对话记录")
        
        stats = await memory.get_stats()
        assert stats['daily_logs_count'] == 1
        assert stats['total_size'] > stats['long_term_size']


class TestTodayYesterdayStrategy:
    """测试"今天+昨天"策略"""
    
    @pytest.mark.asyncio
    async def test_strategy_loads_today_and_yesterday(self, memory):
        """测试策略加载今天和昨天"""
        # 创建今天的日志
        await memory.append_daily("今天的内容", "对话记录")
        
        # 创建昨天的日志
        yesterday = datetime.now() - timedelta(days=1)
        memory._create_daily_file(yesterday)
        yesterday_file = memory._get_daily_file(yesterday)
        content = yesterday_file.read_text(encoding='utf-8')
        content = content.replace("## 对话记录", "## 对话记录\n\n昨天的内容")
        yesterday_file.write_text(content, encoding='utf-8')
        
        # 加载最近 2 天
        result = await memory.load_recent(days=2)
        
        assert "今天的内容" in result
        assert "昨天的内容" in result
    
    @pytest.mark.asyncio
    async def test_strategy_default_is_two_days(self, memory):
        """测试默认策略是 2 天"""
        await memory.append_daily("测试内容", "对话记录")
        
        # 不传 days 参数，应该默认加载 2 天
        result = await memory.load_recent()
        
        today = datetime.now().strftime("%Y年%m月%d日")
        assert today in result


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
