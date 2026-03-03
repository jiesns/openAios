"""Data models for the knowledge graph system."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class EntityType(str, Enum):
    """实体类型枚举"""
    PERSON = "Person"
    ORGANIZATION = "Organization"
    PROJECT = "Project"
    FILE = "File"
    CONCEPT = "Concept"
    TECHNOLOGY = "Technology"
    TASK = "Task"
    EVENT = "Event"


class RelationType(str, Enum):
    """关系类型枚举"""
    BELONGS_TO = "BELONGS_TO"
    DEPENDS_ON = "DEPENDS_ON"
    RELATED_TO = "RELATED_TO"
    CREATED_BY = "CREATED_BY"
    WORKS_ON = "WORKS_ON"
    WORKS_FOR = "WORKS_FOR"
    USES = "USES"
    CONTAINS = "CONTAINS"
    PRECEDES = "PRECEDES"
    MANAGES = "MANAGES"
    CONTRIBUTES_TO = "CONTRIBUTES_TO"
    IMPLEMENTS = "IMPLEMENTS"
    PART_OF = "PART_OF"


@dataclass
class Entity:
    """实体数据模型"""
    
    id: str
    """实体唯一标识"""
    
    type: EntityType
    """实体类型"""
    
    name: str
    """实体名称"""
    
    attributes: Dict[str, Any] = field(default_factory=dict)
    """实体属性"""
    
    confidence: float = 1.0
    """置信度 (0.0-1.0)"""
    
    created_at: datetime = field(default_factory=datetime.now)
    """创建时间"""
    
    updated_at: datetime = field(default_factory=datetime.now)
    """更新时间"""
    
    def __post_init__(self):
        """验证数据"""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")
        
        if not self.name:
            raise ValueError("Entity name cannot be empty")
        
        # 确保 type 是 EntityType 枚举
        if isinstance(self.type, str):
            self.type = EntityType(self.type)
    
    @staticmethod
    def generate_id() -> str:
        """生成唯一 ID"""
        return f"entity_{uuid.uuid4().hex[:12]}"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "type": self.type.value,
            "name": self.name,
            "attributes": self.attributes,
            "confidence": self.confidence,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Entity":
        """从字典创建实体"""
        return cls(
            id=data["id"],
            type=EntityType(data["type"]),
            name=data["name"],
            attributes=data.get("attributes", {}),
            confidence=data.get("confidence", 1.0),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.now(),
            updated_at=datetime.fromisoformat(data["updated_at"]) if "updated_at" in data else datetime.now(),
        )


@dataclass
class Relation:
    """关系数据模型"""
    
    id: str
    """关系唯一标识"""
    
    source_id: str
    """源实体 ID"""
    
    target_id: str
    """目标实体 ID"""
    
    type: RelationType
    """关系类型"""
    
    attributes: Dict[str, Any] = field(default_factory=dict)
    """关系属性"""
    
    confidence: float = 1.0
    """置信度 (0.0-1.0)"""
    
    is_inferred: bool = False
    """是否为推理得出"""
    
    created_at: datetime = field(default_factory=datetime.now)
    """创建时间"""
    
    def __post_init__(self):
        """验证数据"""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")
        
        if not self.source_id or not self.target_id:
            raise ValueError("Source and target IDs cannot be empty")
        
        # 确保 type 是 RelationType 枚举
        if isinstance(self.type, str):
            self.type = RelationType(self.type)
    
    @staticmethod
    def generate_id() -> str:
        """生成唯一 ID"""
        return f"relation_{uuid.uuid4().hex[:12]}"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "type": self.type.value,
            "attributes": self.attributes,
            "confidence": self.confidence,
            "is_inferred": self.is_inferred,
            "created_at": self.created_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Relation":
        """从字典创建关系"""
        return cls(
            id=data["id"],
            source_id=data["source_id"],
            target_id=data["target_id"],
            type=RelationType(data["type"]),
            attributes=data.get("attributes", {}),
            confidence=data.get("confidence", 1.0),
            is_inferred=data.get("is_inferred", False),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.now(),
        )


class QueryType(str, Enum):
    """查询类型枚举"""
    ENTITY = "entity"
    RELATION = "relation"
    PATH = "path"
    AGGREGATE = "aggregate"


@dataclass
class GraphQuery:
    """图查询数据模型"""
    
    query_type: QueryType
    """查询类型"""
    
    filters: Dict[str, Any] = field(default_factory=dict)
    """过滤条件"""
    
    limit: int = 100
    """结果数量限制"""
    
    offset: int = 0
    """结果偏移量"""
    
    def __post_init__(self):
        """验证数据"""
        if self.limit < 0:
            raise ValueError(f"Limit must be non-negative, got {self.limit}")
        
        if self.offset < 0:
            raise ValueError(f"Offset must be non-negative, got {self.offset}")
        
        # 确保 query_type 是 QueryType 枚举
        if isinstance(self.query_type, str):
            self.query_type = QueryType(self.query_type)


@dataclass
class QueryResult:
    """查询结果数据模型"""
    
    entities: List[Entity] = field(default_factory=list)
    """实体列表"""
    
    relations: List[Relation] = field(default_factory=list)
    """关系列表"""
    
    total_count: int = 0
    """总数量"""
    
    has_more: bool = False
    """是否有更多结果"""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "entities": [e.to_dict() for e in self.entities],
            "relations": [r.to_dict() for r in self.relations],
            "total_count": self.total_count,
            "has_more": self.has_more,
        }
