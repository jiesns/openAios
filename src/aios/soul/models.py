"""
SOUL 数据模型
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class Formality(str, Enum):
    """正式程度"""
    FORMAL = "formal"
    CASUAL = "casual"
    TECHNICAL = "technical"


class Tone(str, Enum):
    """语气"""
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"
    ENTHUSIASTIC = "enthusiastic"


@dataclass
class SoulIdentity:
    """代理身份"""
    name: str
    role: str
    theme: Optional[str] = None
    emoji: Optional[str] = None


@dataclass
class CommunicationStyle:
    """沟通风格"""
    formality: str = "casual"  # formal, casual, technical
    tone: str = "friendly"  # friendly, professional, enthusiastic
    language_preferences: Optional[List[str]] = None


@dataclass
class ExampleDialogue:
    """示例对话"""
    user_message: str
    agent_response: str
    context: Optional[str] = None


@dataclass
class Soul:
    """SOUL 数据模型"""
    
    # 必需部分
    identity: SoulIdentity
    communication_style: CommunicationStyle
    behavior_guidelines: List[str]
    
    # 可选部分
    ethical_boundaries: Optional[List[str]] = None
    domain_expertise: Optional[List[str]] = None
    example_dialogues: Optional[List[ExampleDialogue]] = None
    
    # 元数据
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    version: str = "1.0"
    
    def to_prompt(self) -> str:
        """转换为系统提示文本"""
        lines = []
        
        # 身份部分
        lines.append(f"# {self.identity.emoji or ''} {self.identity.name}".strip())
        lines.append(f"\n你是 {self.identity.name}，一个 {self.identity.role}。")
        if self.identity.theme:
            lines.append(f"你的专长领域是：{self.identity.theme}")
        
        # 沟通风格
        lines.append(f"\n## 沟通风格")
        lines.append(f"- 正式程度：{self.communication_style.formality}")
        lines.append(f"- 语气：{self.communication_style.tone}")
        if self.communication_style.language_preferences:
            prefs = "、".join(self.communication_style.language_preferences)
            lines.append(f"- 语言偏好：{prefs}")
        
        # 行为准则
        lines.append(f"\n## 行为准则")
        for i, guideline in enumerate(self.behavior_guidelines, 1):
            lines.append(f"{i}. {guideline}")
        
        # 伦理边界
        if self.ethical_boundaries:
            lines.append(f"\n## 伦理边界")
            for boundary in self.ethical_boundaries:
                lines.append(f"- {boundary}")
        
        # 领域专长
        if self.domain_expertise:
            lines.append(f"\n## 领域专长")
            for expertise in self.domain_expertise:
                lines.append(f"- {expertise}")
        
        # 示例对话
        if self.example_dialogues:
            lines.append(f"\n## 示例对话")
            for i, dialogue in enumerate(self.example_dialogues, 1):
                lines.append(f"\n### 示例 {i}")
                if dialogue.context:
                    lines.append(f"*场景：{dialogue.context}*")
                lines.append(f"用户：{dialogue.user_message}")
                lines.append(f"你：{dialogue.agent_response}")
        
        return "\n".join(lines)


@dataclass
class ValidationResult:
    """验证结果"""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


@dataclass
class CachedSoul:
    """缓存的 SOUL"""
    soul: Soul
    file_mtime: float
    cached_at: datetime


@dataclass
class SoulConfig:
    """SOUL 系统配置"""
    enabled: bool = True
    default_path: str = "SOUL.md"
    hot_reload: bool = True
    max_length: int = 4000
    templates_dir: str = "./templates/souls"
    
    def validate(self):
        """验证配置"""
        if self.max_length < 100:
            raise ValueError("max_length 必须至少为 100")
