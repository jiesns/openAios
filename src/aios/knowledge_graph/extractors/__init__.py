"""Knowledge extraction components."""

__all__ = [
    "EntityExtractor",
    "RelationExtractor",
]

# 延迟导入以避免在 spaCy 未安装时导入失败
def __getattr__(name):
    if name == "EntityExtractor":
        from aios.knowledge_graph.extractors.entity_extractor import EntityExtractor
        return EntityExtractor
    elif name == "RelationExtractor":
        from aios.knowledge_graph.extractors.relation_extractor import RelationExtractor
        return RelationExtractor
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
