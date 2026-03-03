"""
Markdown 记忆层 - 透明、可编辑的记忆系统

提供基于 Markdown 文件的记忆存储，用户可以直接查看和编辑。
"""

import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional
import re

logger = logging.getLogger(__name__)


class MarkdownMemory:
    """Markdown 记忆管理器"""
    
    def __init__(self, workspace_path: Path):
        """
        初始化 Markdown 记忆
        
        Args:
            workspace_path: 工作空间路径
        """
        self.workspace_path = workspace_path
        self.memory_file = workspace_path / "MEMORY.md"
        self.daily_dir = workspace_path / "memory"
        
        # 确保目录存在
        self.daily_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化长期记忆文件
        if not self.memory_file.exists():
            self._create_memory_file()
    
    def _create_memory_file(self):
        """创建初始的 MEMORY.md 文件"""
        content = """# 长期记忆

这个文件存储重要的长期记忆和知识。

## 重要信息

## 偏好设置

## 学到的知识

## 待办事项

---
*最后更新: {date}*
""".format(date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        self.memory_file.write_text(content, encoding='utf-8')
        logger.info(f"创建长期记忆文件: {self.memory_file}")
    
    def _get_daily_file(self, date: Optional[datetime] = None) -> Path:
        """
        获取每日日志文件路径
        
        Args:
            date: 日期，默认为今天
            
        Returns:
            文件路径
        """
        if date is None:
            date = datetime.now()
        
        filename = date.strftime("%Y-%m-%d.md")
        return self.daily_dir / filename
    
    def _create_daily_file(self, date: datetime) -> Path:
        """创建每日日志文件"""
        daily_file = self._get_daily_file(date)
        
        if not daily_file.exists():
            content = """# {date} 日志

## 对话记录

## 重要事件

## 学习内容

---
*创建时间: {timestamp}*
""".format(
                date=date.strftime("%Y年%m月%d日"),
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            daily_file.write_text(content, encoding='utf-8')
            logger.info(f"创建每日日志: {daily_file}")
        
        return daily_file
    
    async def load_recent(self, days: int = 2) -> str:
        """
        加载最近的记忆（长期记忆 + 最近几天的日志）
        
        Args:
            days: 加载最近几天的日志，默认 2 天（今天+昨天）
            
        Returns:
            组合的记忆内容
        """
        memories = []
        
        # 1. 加载长期记忆
        if self.memory_file.exists():
            long_term = self.memory_file.read_text(encoding='utf-8')
            memories.append("# 长期记忆\n\n" + long_term)
        
        # 2. 加载最近几天的日志
        for i in range(days):
            date = datetime.now() - timedelta(days=i)
            daily_file = self._get_daily_file(date)
            
            if daily_file.exists():
                daily_content = daily_file.read_text(encoding='utf-8')
                date_str = date.strftime("%Y年%m月%d日")
                memories.append(f"\n\n# {date_str} 日志\n\n{daily_content}")
        
        combined = "\n".join(memories)
        logger.debug(f"加载了 {len(memories)} 个记忆片段")
        
        return combined
    
    async def append_daily(self, content: str, section: str = "对话记录"):
        """
        追加内容到今天的日志
        
        Args:
            content: 要追加的内容
            section: 要追加到的章节，默认"对话记录"
        """
        try:
            # 获取今天的日志文件
            daily_file = self._create_daily_file(datetime.now())
            
            # 读取现有内容
            existing = daily_file.read_text(encoding='utf-8')
            
            # 查找章节位置
            section_pattern = f"## {section}"
            if section_pattern in existing:
                # 在章节后追加
                parts = existing.split(section_pattern, 1)
                if len(parts) == 2:
                    # 找到下一个章节或文件结尾
                    next_section = re.search(r'\n## ', parts[1])
                    if next_section:
                        pos = next_section.start()
                        new_content = (
                            parts[0] + section_pattern + 
                            parts[1][:pos] + 
                            f"\n\n{content}\n" +
                            parts[1][pos:]
                        )
                    else:
                        new_content = (
                            parts[0] + section_pattern + 
                            parts[1] + 
                            f"\n\n{content}\n"
                        )
                    
                    daily_file.write_text(new_content, encoding='utf-8')
                    logger.debug(f"追加内容到 {section} 章节")
            else:
                # 章节不存在，追加到文件末尾
                daily_file.write_text(
                    existing + f"\n\n## {section}\n\n{content}\n",
                    encoding='utf-8'
                )
                logger.debug(f"创建新章节 {section} 并追加内容")
                
        except Exception as e:
            logger.error(f"追加每日日志失败: {e}")
    
    async def update_long_term(self, content: str, section: str = "重要信息"):
        """
        更新长期记忆
        
        Args:
            content: 要更新的内容
            section: 要更新的章节，默认"重要信息"
        """
        try:
            # 读取现有内容
            existing = self.memory_file.read_text(encoding='utf-8')
            
            # 查找章节位置
            section_pattern = f"## {section}"
            if section_pattern in existing:
                # 替换章节内容
                parts = existing.split(section_pattern, 1)
                if len(parts) == 2:
                    # 找到下一个章节或文件结尾
                    next_section = re.search(r'\n## ', parts[1])
                    if next_section:
                        pos = next_section.start()
                        new_content = (
                            parts[0] + section_pattern + 
                            f"\n\n{content}\n" +
                            parts[1][pos:]
                        )
                    else:
                        new_content = (
                            parts[0] + section_pattern + 
                            f"\n\n{content}\n"
                        )
                    
                    self.memory_file.write_text(new_content, encoding='utf-8')
                    logger.info(f"更新长期记忆 {section} 章节")
            else:
                # 章节不存在，追加到文件末尾
                self.memory_file.write_text(
                    existing + f"\n\n## {section}\n\n{content}\n",
                    encoding='utf-8'
                )
                logger.info(f"创建新章节 {section} 并添加内容")
            
            # 更新时间戳
            await self._update_timestamp()
            
        except Exception as e:
            logger.error(f"更新长期记忆失败: {e}")
    
    async def _update_timestamp(self):
        """更新长期记忆的时间戳"""
        try:
            content = self.memory_file.read_text(encoding='utf-8')
            
            # 更新时间戳
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_timestamp = f"*最后更新: {timestamp}*"
            
            # 替换旧时间戳
            content = re.sub(
                r'\*最后更新:.*?\*',
                new_timestamp,
                content
            )
            
            self.memory_file.write_text(content, encoding='utf-8')
            
        except Exception as e:
            logger.error(f"更新时间戳失败: {e}")
    
    async def search(self, query: str) -> List[str]:
        """
        搜索记忆内容
        
        Args:
            query: 搜索关键词
            
        Returns:
            匹配的内容片段列表
        """
        results = []
        query_lower = query.lower()
        
        try:
            # 搜索长期记忆
            if self.memory_file.exists():
                content = self.memory_file.read_text(encoding='utf-8')
                lines = content.split('\n')
                
                for i, line in enumerate(lines):
                    if query_lower in line.lower():
                        # 获取上下文（前后各 2 行）
                        start = max(0, i - 2)
                        end = min(len(lines), i + 3)
                        context = '\n'.join(lines[start:end])
                        results.append(f"[长期记忆]\n{context}")
            
            # 搜索最近 7 天的日志
            for i in range(7):
                date = datetime.now() - timedelta(days=i)
                daily_file = self._get_daily_file(date)
                
                if daily_file.exists():
                    content = daily_file.read_text(encoding='utf-8')
                    lines = content.split('\n')
                    
                    for j, line in enumerate(lines):
                        if query_lower in line.lower():
                            start = max(0, j - 2)
                            end = min(len(lines), j + 3)
                            context = '\n'.join(lines[start:end])
                            date_str = date.strftime("%Y-%m-%d")
                            results.append(f"[{date_str}]\n{context}")
            
            logger.debug(f"搜索 '{query}' 找到 {len(results)} 个结果")
            
        except Exception as e:
            logger.error(f"搜索记忆失败: {e}")
        
        return results
    
    async def get_stats(self) -> dict:
        """获取记忆统计信息"""
        stats = {
            'long_term_size': 0,
            'daily_logs_count': 0,
            'total_size': 0
        }
        
        try:
            # 长期记忆大小
            if self.memory_file.exists():
                stats['long_term_size'] = self.memory_file.stat().st_size
            
            # 每日日志数量和总大小
            if self.daily_dir.exists():
                daily_files = list(self.daily_dir.glob("*.md"))
                stats['daily_logs_count'] = len(daily_files)
                stats['total_size'] = sum(f.stat().st_size for f in daily_files)
            
            stats['total_size'] += stats['long_term_size']
            
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
        
        return stats
