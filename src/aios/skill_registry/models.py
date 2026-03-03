"""
技能注册表数据模型
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, List, Dict
from enum import Enum


class SkillCategory(str, Enum):
    """技能分类"""
    UTILITY = "utility"
    PRODUCTIVITY = "productivity"
    ENTERTAINMENT = "entertainment"
    DEVELOPMENT = "development"
    DATA = "data"
    COMMUNICATION = "communication"
    OTHER = "other"


class SkillStatus(str, Enum):
    """技能状态"""
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    BETA = "beta"
    ARCHIVED = "archived"


@dataclass
class SkillMetadata:
    """技能元数据"""
    id: str
    name: str
    version: str
    author: str
    description: str
    category: SkillCategory
    tags: List[str] = field(default_factory=list)
    rating: float = 0.0
    downloads: int = 0
    dependencies: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    repository: Optional[str] = None
    homepage: Optional[str] = None
    license: str = "MIT"
    status: SkillStatus = SkillStatus.ACTIVE
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """转换为字典"""
        data = asdict(self)
        data['category'] = self.category.value
        data['status'] = self.status.value
        if self.created_at:
            data['created_at'] = self.created_at.isoformat()
        if self.updated_at:
            data['updated_at'] = self.updated_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SkillMetadata':
        """从字典创建"""
        data = data.copy()
        if 'category' in data:
            data['category'] = SkillCategory(data['category'])
        if 'status' in data:
            data['status'] = SkillStatus(data['status'])
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'updated_at' in data and isinstance(data['updated_at'], str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)


@dataclass
class SkillRating:
    """技能评分"""
    skill_id: str
    user_id: str
    rating: int  # 1-5
    comment: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'skill_id': self.skill_id,
            'user_id': self.user_id,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SkillRating':
        """从字典创建"""
        data = data.copy()
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)


@dataclass
class Skill:
    """技能完整信息"""
    metadata: SkillMetadata
    file_path: Optional[str] = None
    installed: bool = False
    install_path: Optional[str] = None
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'metadata': self.metadata.to_dict(),
            'file_path': self.file_path,
            'installed': self.installed,
            'install_path': self.install_path
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Skill':
        """从字典创建"""
        data = data.copy()
        data['metadata'] = SkillMetadata.from_dict(data['metadata'])
        return cls(**data)


@dataclass
class SkillSearchQuery:
    """技能搜索查询"""
    keyword: Optional[str] = None
    category: Optional[SkillCategory] = None
    tags: Optional[List[str]] = None
    min_rating: Optional[float] = None
    author: Optional[str] = None
    status: Optional[SkillStatus] = None
    limit: int = 20
    offset: int = 0


@dataclass
class SkillSearchResult:
    """技能搜索结果"""
    skills: List[Skill]
    total: int
    offset: int
    limit: int
