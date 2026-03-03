"""
AIOS Knowledge Graph System

自动从对话和任务中提取结构化知识，构建实体-关系图谱，
并提供基于图谱的智能推理和推荐能力。
"""

__version__ = "0.1.0"

from aios.knowledge_graph.core.models import (
    Entity, 
    Relation, 
    GraphQuery,
    EntityType,
    RelationType,
)

__all__ = [
    "Entity",
    "Relation",
    "GraphQuery",
    "EntityType",
    "RelationType",
]

# 延迟导入 KnowledgeGraphManager 以避免循环依赖
def __getattr__(name):
    if name == "KnowledgeGraphManager":
        from aios.knowledge_graph.core.manager import KnowledgeGraphManager
        return KnowledgeGraphManager
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
