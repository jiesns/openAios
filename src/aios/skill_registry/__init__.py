"""
AIOS v2 - 技能注册表系统

提供技能的搜索、安装、评分和管理功能。
"""

from .models import Skill, SkillMetadata, SkillRating, SkillCategory
from .registry import SkillRegistry
from .installer import SkillInstaller
from .manager import SkillManager

__all__ = [
    "Skill",
    "SkillMetadata",
    "SkillRating",
    "SkillCategory",
    "SkillRegistry",
    "SkillInstaller",
    "SkillManager",
]
