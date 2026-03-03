"""Query components for knowledge graph."""

__all__ = ["QueryEngine"]

# 延迟导入
def __getattr__(name):
    if name == "QueryEngine":
        from aios.knowledge_graph.query.query_engine import QueryEngine
        return QueryEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
