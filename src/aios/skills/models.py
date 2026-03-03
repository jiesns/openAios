"""
AIOS v2 技能数据模型

定义技能元数据和相关数据结构。
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class SkillMetadata:
    """
    技能元数据
    
    包含技能的所有描述信息。
    """
    
    id: str
    """技能唯一标识符"""
    
    name: str
    """技能名称"""
    
    version: str
    """版本号（语义化版本）"""
    
    author: str
    """作者名称"""
    
    description: str
    """技能描述"""
    
    category: str
    """类别（如 utility, entertainment, productivity）"""
    
    tags: List[str] = field(default_factory=list)
    """标签列表"""
    
    rating: float = 0.0
    """平均评分（0-5）"""
    
    downloads: int = 0
    """下载次数"""
    
    dependencies: List[str] = field(default_factory=list)
    """依赖的其他技能"""
    
    permissions: List[str] = field(default_factory=list)
    """需要的权限"""
    
    repository: str = ""
    """代码仓库 URL"""
    
    created_at: Optional[datetime] = None
    """创建时间"""
    
    updated_at: Optional[datetime] = None
    """更新时间"""
    
    def __post_init__(self):
        """初始化后处理"""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "description": self.description,
            "category": self.category,
            "tags": self.tags,
            "rating": self.rating,
            "downloads": self.downloads,
            "dependencies": self.dependencies,
            "permissions": self.permissions,
            "repository": self.repository,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillMetadata":
        """从字典创建"""
        # 转换时间字段
        if "created_at" in data and isinstance(data["created_at"], str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        
        return cls(**data)
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> "SkillMetadata":
        """从 JSON 字符串创建"""
        data = json.loads(json_str)
        return cls.from_dict(data)


@dataclass
class Skill:
    """
    技能完整信息
    
    包含元数据和实际内容。
    """
    
    metadata: SkillMetadata
    """技能元数据"""
    
    content: str = ""
    """技能内容（SKILL.md）"""
    
    files: Dict[str, str] = field(default_factory=dict)
    """技能文件（文件名 -> 内容）"""
    
    installed: bool = False
    """是否已安装"""
    
    install_path: Optional[str] = None
    """安装路径"""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "metadata": self.metadata.to_dict(),
            "content": self.content,
            "files": self.files,
            "installed": self.installed,
            "install_path": self.install_path
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Skill":
        """从字典创建"""
        metadata = SkillMetadata.from_dict(data["metadata"])
        return cls(
            metadata=metadata,
            content=data.get("content", ""),
            files=data.get("files", {}),
            installed=data.get("installed", False),
            install_path=data.get("install_path")
        )
    
    @property
    def id(self) -> str:
        """技能 ID"""
        return self.metadata.id
    
    @property
    def name(self) -> str:
        """技能名称"""
        return self.metadata.name
    
    @property
    def version(self) -> str:
        """版本号"""
        return self.metadata.version
    
    def __repr__(self) -> str:
        status = "已安装" if self.installed else "未安装"
        return f"Skill(id={self.id}, name={self.name}, version={self.version}, status={status})"
