"""Inference engine for knowledge graph reasoning."""

from typing import List, Dict, Any, Set, Tuple, Optional
from collections import defaultdict

from aios.knowledge_graph.core.models import Entity, Relation, RelationType
from aios.knowledge_graph.storage.graph_store import GraphStore


class InferenceEngine:
    """推理引擎，基于图谱进行知识推理"""
    
    # 传递性关系
    TRANSITIVE_RELATIONS = {
        RelationType.DEPENDS_ON,
        RelationType.CONTAINS,
        RelationType.PRECEDES,
    }
    
    # 对称性关系
    SYMMETRIC_RELATIONS = {
        RelationType.RELATED_TO,
    }
    
    # 层次关系
    HIERARCHICAL_RELATIONS = {
        RelationType.BELONGS_TO,
        RelationType.CONTAINS,
    }
    
    def __init__(self, graph_store: GraphStore, confidence_threshold: float = 0.5):
        """
        初始化推理引擎
        
        Args:
            graph_store: 图存储实例
            confidence_threshold: 推理结果的最小置信度阈值
        """
        self.graph_store = graph_store
        self.confidence_threshold = confidence_threshold
        self._inference_cache: Dict[str, List[Relation]] = {}
    
    def infer_transitive_relations(
        self,
        relation_type: RelationType,
        max_depth: int = 3
    ) -> List[Relation]:
        """
        传递性推理
        
        例如：如果 A depends_on B，B depends_on C，则推理出 A depends_on C
        
        Args:
            relation_type: 关系类型
            max_depth: 最大推理深度
            
        Returns:
            推理出的关系列表
        """
        if relation_type not in self.TRANSITIVE_RELATIONS:
            return []
        
        cache_key = f"transitive_{relation_type.value}_{max_depth}"
        if cache_key in self._inference_cache:
            return self._inference_cache[cache_key]
        
        inferred_relations = []
        
        # 获取该类型的所有关系
        relations = self.graph_store.get_relations_by_type(relation_type)
        
        # 构建关系图
        graph: Dict[str, List[str]] = defaultdict(list)
        for rel in relations:
            graph[rel.source_id].append(rel.target_id)
        
        # 对每个起点进行 DFS
        for source_id in graph.keys():
            visited = set()
            self._dfs_transitive(
                source_id, source_id, graph, visited, 
                inferred_relations, relation_type, max_depth, 0
            )
        
        # 过滤已存在的关系
        existing_keys = {
            (r.source_id, r.target_id, r.type.value) 
            for r in relations
        }
        
        inferred_relations = [
            r for r in inferred_relations
            if (r.source_id, r.target_id, r.type.value) not in existing_keys
        ]
        
        # 过滤低置信度的推理
        inferred_relations = [
            r for r in inferred_relations
            if r.confidence >= self.confidence_threshold
        ]
        
        self._inference_cache[cache_key] = inferred_relations
        return inferred_relations
    
    def _dfs_transitive(
        self,
        start: str,
        current: str,
        graph: Dict[str, List[str]],
        visited: Set[str],
        results: List[Relation],
        relation_type: RelationType,
        max_depth: int,
        depth: int
    ) -> None:
        """DFS 辅助函数用于传递性推理"""
        if depth >= max_depth:
            return
        
        visited.add(current)
        
        for neighbor in graph.get(current, []):
            if neighbor not in visited and neighbor != start:
                # 推理出新关系
                confidence = self._calculate_transitive_confidence(depth + 1)
                
                relation = Relation(
                    id=Relation.generate_id(),
                    source_id=start,
                    target_id=neighbor,
                    type=relation_type,
                    confidence=confidence,
                    is_inferred=True,
                    attributes={"inference_type": "transitive", "depth": depth + 1}
                )
                results.append(relation)
                
                # 继续递归
                self._dfs_transitive(
                    start, neighbor, graph, visited,
                    results, relation_type, max_depth, depth + 1
                )
    
    def infer_symmetric_relations(self) -> List[Relation]:
        """
        对称性推理
        
        例如：如果 A related_to B，则推理出 B related_to A
        
        Returns:
            推理出的关系列表
        """
        cache_key = "symmetric"
        if cache_key in self._inference_cache:
            return self._inference_cache[cache_key]
        
        inferred_relations = []
        
        for relation_type in self.SYMMETRIC_RELATIONS:
            relations = self.graph_store.get_relations_by_type(relation_type)
            
            # 构建已存在的关系集合
            existing = {
                (r.source_id, r.target_id) for r in relations
            }
            
            for rel in relations:
                # 检查反向关系是否存在
                reverse_key = (rel.target_id, rel.source_id)
                if reverse_key not in existing:
                    # 推理出反向关系
                    confidence = rel.confidence * 0.95  # 略微降低置信度
                    
                    inferred = Relation(
                        id=Relation.generate_id(),
                        source_id=rel.target_id,
                        target_id=rel.source_id,
                        type=relation_type,
                        confidence=confidence,
                        is_inferred=True,
                        attributes={"inference_type": "symmetric", "original_relation": rel.id}
                    )
                    
                    if confidence >= self.confidence_threshold:
                        inferred_relations.append(inferred)
        
        self._inference_cache[cache_key] = inferred_relations
        return inferred_relations
    
    def infer_hierarchical_relations(self) -> List[Relation]:
        """
        层次推理
        
        例如：如果 A belongs_to B，B belongs_to C，则 A 也间接 belongs_to C
        
        Returns:
            推理出的关系列表
        """
        cache_key = "hierarchical"
        if cache_key in self._inference_cache:
            return self._inference_cache[cache_key]
        
        inferred_relations = []
        
        for relation_type in self.HIERARCHICAL_RELATIONS:
            # 使用传递性推理
            transitive = self.infer_transitive_relations(relation_type, max_depth=5)
            inferred_relations.extend(transitive)
        
        self._inference_cache[cache_key] = inferred_relations
        return inferred_relations
    
    def infer_all(self) -> List[Relation]:
        """
        执行所有推理规则
        
        Returns:
            所有推理出的关系列表
        """
        all_inferred = []
        
        # 传递性推理
        for relation_type in self.TRANSITIVE_RELATIONS:
            inferred = self.infer_transitive_relations(relation_type)
            all_inferred.extend(inferred)
        
        # 对称性推理
        symmetric = self.infer_symmetric_relations()
        all_inferred.extend(symmetric)
        
        # 去重
        seen = set()
        unique_inferred = []
        for rel in all_inferred:
            key = (rel.source_id, rel.target_id, rel.type.value)
            if key not in seen:
                seen.add(key)
                unique_inferred.append(rel)
        
        return unique_inferred
    
    def apply_inferences(self, add_to_graph: bool = True) -> List[Relation]:
        """
        应用推理结果到图谱
        
        Args:
            add_to_graph: 是否将推理结果添加到图谱
            
        Returns:
            推理出的关系列表
        """
        inferred = self.infer_all()
        
        if add_to_graph:
            for relation in inferred:
                try:
                    self.graph_store.add_relation(relation)
                except ValueError:
                    # 实体不存在，跳过
                    pass
        
        return inferred
    
    def _calculate_transitive_confidence(self, depth: int) -> float:
        """
        计算传递性推理的置信度
        
        Args:
            depth: 推理深度
            
        Returns:
            置信度
        """
        # 随着深度增加，置信度降低
        base_confidence = 0.8
        decay_factor = 0.9
        
        confidence = base_confidence * (decay_factor ** depth)
        return max(confidence, self.confidence_threshold)
    
    def clear_cache(self) -> None:
        """清空推理缓存"""
        self._inference_cache.clear()
    
    def get_inference_stats(self) -> Dict[str, Any]:
        """
        获取推理统计信息
        
        Returns:
            统计信息字典
        """
        all_inferred = self.infer_all()
        
        inference_types = defaultdict(int)
        for rel in all_inferred:
            inf_type = rel.attributes.get("inference_type", "unknown")
            inference_types[inf_type] += 1
        
        avg_confidence = sum(r.confidence for r in all_inferred) / len(all_inferred) if all_inferred else 0.0
        
        return {
            "total_inferred": len(all_inferred),
            "inference_types": dict(inference_types),
            "avg_confidence": avg_confidence,
            "cache_size": len(self._inference_cache)
        }
