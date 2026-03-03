"""Core components of the knowledge graph system."""

from aios.knowledge_graph.core.models import Entity, Relation, GraphQuery

__all__ = [
    "Entity",
    "Relation",
    "GraphQuery",
]

# 延迟导入 KnowledgeGraphManager
def __getattr__(name):
    if name == "KnowledgeGraphManager":
        from aios.knowledge_graph.core.manager import KnowledgeGraphManager
        return KnowledgeGraphManager
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
