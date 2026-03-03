"""
SOUL 加载器 - 负责加载和解析 SOUL.md 文件
"""

import re
import logging
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from .models import (
    Soul,
    SoulIdentity,
    CommunicationStyle,
    ExampleDialogue,
)

logger = logging.getLogger(__name__)


class SoulLoadError(Exception):
    """SOUL 加载错误"""
    pass


class SoulParseError(Exception):
    """SOUL 解析错误"""
    pass


class SoulLoader:
    """SOUL 加载器"""
    
    def __init__(self, workspace_path: Path):
        """
        初始化加载器
        
        Args:
            workspace_path: 工作空间路径
        """
        self.workspace_path = workspace_path
        self.soul_file = workspace_path / "SOUL.md"
    
    async def load(self) -> Optional[Soul]:
        """
        加载 SOUL 文件
        
        Returns:
            Soul 对象，如果文件不存在或加载失败则返回 None
        """
        try:
            if not self.soul_file.exists():
                logger.debug(f"SOUL 文件不存在: {self.soul_file}")
                return None
            
            # 读取文件
            content = self.soul_file.read_text(encoding='utf-8')
            
            # 解析内容
            soul = self._parse_markdown(content)
            
            # 设置元数据
            stat = self.soul_file.stat()
            soul.updated_at = datetime.fromtimestamp(stat.st_mtime)
            
            logger.info(f"成功加载 SOUL: {self.soul_file}")
            return soul
            
        except Exception as e:
            logger.error(f"加载 SOUL 失败: {self.soul_file}, 错误: {e}")
            raise SoulLoadError(f"加载 SOUL 失败: {e}") from e
    
    def _parse_markdown(self, content: str) -> Soul:
        """
        解析 Markdown 内容
        
        Args:
            content: Markdown 文本
            
        Returns:
            Soul 对象
        """
        try:
            # 解析各个部分
            identity = self._parse_identity(content)
            communication_style = self._parse_communication_style(content)
            behavior_guidelines = self._parse_behavior_guidelines(content)
            ethical_boundaries = self._parse_ethical_boundaries(content)
            domain_expertise = self._parse_domain_expertise(content)
            example_dialogues = self._parse_example_dialogues(content)
            
            # 解析元数据
            version = self._extract_version(content)
            created_at = self._extract_created_at(content)
            
            return Soul(
                identity=identity,
                communication_style=communication_style,
                behavior_guidelines=behavior_guidelines,
                ethical_boundaries=ethical_boundaries,
                domain_expertise=domain_expertise,
                example_dialogues=example_dialogues,
                version=version or "1.0",
                created_at=created_at,
            )
            
        except Exception as e:
            logger.error(f"解析 SOUL 失败: {e}")
            raise SoulParseError(f"解析 SOUL 失败: {e}") from e
    
    def _parse_identity(self, content: str) -> SoulIdentity:
        """解析身份部分"""
        # 提取名称（从标题）
        name_match = re.search(r'#\s*SOUL:\s*(.+)', content, re.IGNORECASE)
        name = name_match.group(1).strip() if name_match else "Agent"
        
        # 提取 emoji
        emoji_match = re.search(r'\*\*Emoji\*\*:\s*(.+)', content, re.IGNORECASE)
        emoji = emoji_match.group(1).strip() if emoji_match else None
        
        # 提取角色
        role_match = re.search(r'\*\*角色\*\*:\s*(.+)', content, re.IGNORECASE)
        if not role_match:
            role_match = re.search(r'\*\*Role\*\*:\s*(.+)', content, re.IGNORECASE)
        role = role_match.group(1).strip() if role_match else "助手"
        
        # 提取主题
        theme_match = re.search(r'\*\*主题\*\*:\s*(.+)', content, re.IGNORECASE)
        if not theme_match:
            theme_match = re.search(r'\*\*Theme\*\*:\s*(.+)', content, re.IGNORECASE)
        theme = theme_match.group(1).strip() if theme_match else None
        
        return SoulIdentity(
            name=name,
            role=role,
            theme=theme,
            emoji=emoji
        )
    
    def _parse_communication_style(self, content: str) -> CommunicationStyle:
        """解析沟通风格"""
        # 提取正式程度
        formality_match = re.search(
            r'\*\*正式程度\*\*:\s*(.+)',
            content,
            re.IGNORECASE
        )
        if not formality_match:
            formality_match = re.search(
                r'\*\*Formality\*\*:\s*(.+)',
                content,
                re.IGNORECASE
            )
        formality = formality_match.group(1).strip() if formality_match else "casual"
        
        # 提取语气
        tone_match = re.search(r'\*\*语气\*\*:\s*(.+)', content, re.IGNORECASE)
        if not tone_match:
            tone_match = re.search(r'\*\*Tone\*\*:\s*(.+)', content, re.IGNORECASE)
        tone = tone_match.group(1).strip() if tone_match else "friendly"
        
        # 提取语言偏好
        prefs_match = re.search(
            r'\*\*语言偏好\*\*:\s*(.+)',
            content,
            re.IGNORECASE
        )
        if not prefs_match:
            prefs_match = re.search(
                r'\*\*Language Preferences\*\*:\s*(.+)',
                content,
                re.IGNORECASE
            )
        language_preferences = None
        if prefs_match:
            prefs_text = prefs_match.group(1).strip()
            language_preferences = [p.strip() for p in prefs_text.split('、')]
        
        return CommunicationStyle(
            formality=formality,
            tone=tone,
            language_preferences=language_preferences
        )
    
    def _parse_behavior_guidelines(self, content: str) -> List[str]:
        """解析行为准则"""
        guidelines = []
        
        # 查找行为准则部分
        section_match = re.search(
            r'##\s*行为准则.*?\n(.*?)(?=\n##|\Z)',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if not section_match:
            section_match = re.search(
                r'##\s*Behavior Guidelines.*?\n(.*?)(?=\n##|\Z)',
                content,
                re.IGNORECASE | re.DOTALL
            )
        
        if section_match:
            section_content = section_match.group(1)
            # 提取列表项
            for line in section_content.split('\n'):
                line = line.strip()
                # 匹配数字列表或无序列表
                match = re.match(r'(?:\d+\.|-|\*)\s*(.+)', line)
                if match:
                    guidelines.append(match.group(1).strip())
        
        return guidelines if guidelines else ["提供有帮助的响应"]
    
    def _parse_ethical_boundaries(self, content: str) -> Optional[List[str]]:
        """解析伦理边界"""
        boundaries = []
        
        section_match = re.search(
            r'##\s*伦理边界.*?\n(.*?)(?=\n##|\Z)',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if not section_match:
            section_match = re.search(
                r'##\s*Ethical Boundaries.*?\n(.*?)(?=\n##|\Z)',
                content,
                re.IGNORECASE | re.DOTALL
            )
        
        if section_match:
            section_content = section_match.group(1)
            for line in section_content.split('\n'):
                line = line.strip()
                match = re.match(r'[-\*]\s*(.+)', line)
                if match:
                    boundaries.append(match.group(1).strip())
        
        return boundaries if boundaries else None
    
    def _parse_domain_expertise(self, content: str) -> Optional[List[str]]:
        """解析领域专长"""
        expertise = []
        
        section_match = re.search(
            r'##\s*领域专长.*?\n(.*?)(?=\n##|\Z)',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if not section_match:
            section_match = re.search(
                r'##\s*Domain Expertise.*?\n(.*?)(?=\n##|\Z)',
                content,
                re.IGNORECASE | re.DOTALL
            )
        
        if section_match:
            section_content = section_match.group(1)
            for line in section_content.split('\n'):
                line = line.strip()
                match = re.match(r'[-\*]\s*(.+)', line)
                if match:
                    expertise.append(match.group(1).strip())
        
        return expertise if expertise else None
    
    def _parse_example_dialogues(self, content: str) -> Optional[List[ExampleDialogue]]:
        """解析示例对话"""
        dialogues = []
        
        # 查找示例对话部分
        section_match = re.search(
            r'##\s*示例对话.*?\n(.*?)(?=\n##|\Z)',
            content,
            re.IGNORECASE | re.DOTALL
        )
        if not section_match:
            section_match = re.search(
                r'##\s*Example Dialogues.*?\n(.*?)(?=\n##|\Z)',
                content,
                re.IGNORECASE | re.DOTALL
            )
        
        if section_match:
            section_content = section_match.group(1)
            
            # 分割各个示例
            examples = re.split(r'###\s*示例\s*\d+', section_content)
            for example in examples[1:]:  # 跳过第一个空元素
                # 提取用户消息和代理响应
                user_match = re.search(r'\*\*用户\*\*:\s*(.+)', example, re.IGNORECASE)
                if not user_match:
                    user_match = re.search(r'\*\*User\*\*:\s*(.+)', example, re.IGNORECASE)
                
                agent_match = re.search(r'\*\*代理\*\*:\s*(.+)', example, re.IGNORECASE)
                if not agent_match:
                    agent_match = re.search(r'\*\*Agent\*\*:\s*(.+)', example, re.IGNORECASE)
                if not agent_match:
                    agent_match = re.search(r'\*\*你\*\*:\s*(.+)', example, re.IGNORECASE)
                
                if user_match and agent_match:
                    dialogues.append(ExampleDialogue(
                        user_message=user_match.group(1).strip(),
                        agent_response=agent_match.group(1).strip()
                    ))
        
        return dialogues if dialogues else None
    
    def _extract_version(self, content: str) -> Optional[str]:
        """提取版本信息"""
        match = re.search(r'\*版本:\s*(.+)\*', content, re.IGNORECASE)
        if not match:
            match = re.search(r'\*Version:\s*(.+)\*', content, re.IGNORECASE)
        return match.group(1).strip() if match else None
    
    def _extract_created_at(self, content: str) -> Optional[datetime]:
        """提取创建时间"""
        match = re.search(r'\*创建时间:\s*(.+)\*', content, re.IGNORECASE)
        if not match:
            match = re.search(r'\*Created:\s*(.+)\*', content, re.IGNORECASE)
        
        if match:
            try:
                date_str = match.group(1).strip()
                return datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                pass
        
        return None
