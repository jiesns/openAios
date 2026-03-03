"""Inference components for knowledge graph."""

__all__ = ["InferenceEngine"]

# 延迟导入
def __getattr__(name):
    if name == "InferenceEngine":
        from aios.knowledge_graph.inference.inference_engine import InferenceEngine
        return InferenceEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
