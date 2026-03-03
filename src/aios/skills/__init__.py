"""
AIOS v2 技能注册表模块

提供技能搜索、安装、更新和管理功能。
"""

from .models import Skill, SkillMetadata
from .registry import SkillRegistry
from .installer import SkillInstaller

__all__ = [
    "Skill",
    "SkillMetadata",
    "SkillRegistry",
    "SkillInstaller",
]
