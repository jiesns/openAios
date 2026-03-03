"""Query engine for knowledge graph."""

from typing import List, Dict, Any, Optional, Callable
from collections import deque

from aios.knowledge_graph.core.models import (
    Entity, Relation, EntityType, RelationType, 
    GraphQuery, QueryResult, QueryType
)
from aios.knowledge_graph.storage.graph_store import GraphStore


class QueryEngine:
    """查询引擎，提供图谱查询功能"""
    
    def __init__(self, graph_store: GraphStore):
        """
        初始化查询引擎
        
        Args:
            graph_store: 图存储实例
        """
        self.graph_store = graph_store
    
    def execute(self, query: GraphQuery) -> QueryResult:
        """
        执行查询
        
        Args:
            query: 查询对象
            
        Returns:
            查询结果
        """
        if query.query_type == QueryType.ENTITY:
            return self._query_entities(query)
        elif query.query_type == QueryType.RELATION:
            return self._query_relations(query)
        elif query.query_type == QueryType.PATH:
            return self._query_paths(query)
        elif query.query_type == QueryType.AGGREGATE:
            return self._query_aggregate(query)
        else:
            raise ValueError(f"Unknown query type: {query.query_type}")
    
    def _query_entities(self, query: GraphQuery) -> QueryResult:
        """查询实体"""
        filters = query.filters
        
        # 获取所有实体
        all_entities = list(self.graph_store.entity_index.values())
        
        # 应用过滤器
        filtered = self._apply_entity_filters(all_entities, filters)
        
        # 分页
        total_count = len(filtered)
        start = query.offset
        end = start + query.limit
        paginated = filtered[start:end]
        
        return QueryResult(
            entities=paginated,
            relations=[],
            total_count=total_count,
            has_more=end < total_count
        )
    
    def _query_relations(self, query: GraphQuery) -> QueryResult:
        """查询关系"""
        filters = query.filters
        
        # 获取所有关系
        all_relations = list(self.graph_store.relation_index.values())
        
        # 应用过滤器
        filtered = self._apply_relation_filters(all_relations, filters)
        
        # 分页
        total_count = len(filtered)
        start = query.offset
        end = start + query.limit
        paginated = filtered[start:end]
        
        return QueryResult(
            entities=[],
            relations=paginated,
            total_count=total_count,
            has_more=end < total_count
        )
    
    def _query_paths(self, query: GraphQuery) -> QueryResult:
        """查询路径"""
        filters = query.filters
        
        source_id = filters.get("source_id")
        target_id = filters.get("target_id")
        max_depth = filters.get("max_depth", 5)
        
        if not source_id or not target_id:
            raise ValueError("Path query requires source_id and target_id")
        
        # 查找路径
        paths = self.graph_store.find_path(source_id, target_id, max_depth)
        
        # 收集路径上的实体和关系
        entities = []
        relations = []
        entity_ids = set()
        
        for path in paths[:query.limit]:
            for entity_id in path:
                if entity_id not in entity_ids:
                    entity = self.graph_store.get_entity(entity_id)
                    if entity:
                        entities.append(entity)
                        entity_ids.add(entity_id)
            
            # 收集路径上的关系
            for i in range(len(path) - 1):
                source = path[i]
                target = path[i + 1]
                
                # 查找连接这两个节点的关系
                for rel in self.graph_store.relation_index.values():
                    if rel.source_id == source and rel.target_id == target:
                        if rel not in relations:
                            relations.append(rel)
        
        return QueryResult(
            entities=entities,
            relations=relations,
            total_count=len(paths),
            has_more=len(paths) > query.limit
        )
    
    def _query_aggregate(self, query: GraphQuery) -> QueryResult:
        """聚合查询"""
        filters = query.filters
        agg_type = filters.get("type", "count")
        
        if agg_type == "count":
            entity_count = len(self.graph_store.entity_index)
            relation_count = len(self.graph_store.relation_index)
            
            return QueryResult(
                entities=[],
                relations=[],
                total_count=entity_count + relation_count,
                has_more=False
            )
        
        elif agg_type == "stats":
            stats = self.graph_store.get_stats()
            
            return QueryResult(
                entities=[],
                relations=[],
                total_count=stats["entity_count"] + stats["relation_count"],
                has_more=False
            )
        
        else:
            raise ValueError(f"Unknown aggregate type: {agg_type}")
    
    def _apply_entity_filters(
        self, 
        entities: List[Entity], 
        filters: Dict[str, Any]
    ) -> List[Entity]:
        """应用实体过滤器"""
        result = entities
        
        # 按类型过滤
        if "type" in filters:
            entity_type = filters["type"]
            if isinstance(entity_type, str):
                entity_type = EntityType(entity_type)
            result = [e for e in result if e.type == entity_type]
        
        # 按名称过滤
        if "name" in filters:
            name = filters["name"].lower()
            result = [e for e in result if name in e.name.lower()]
        
        # 按置信度过滤
        if "min_confidence" in filters:
            min_conf = filters["min_confidence"]
            result = [e for e in result if e.confidence >= min_conf]
        
        # 按 ID 过滤
        if "id" in filters:
            entity_id = filters["id"]
            result = [e for e in result if e.id == entity_id]
        
        # 按属性过滤
        if "attributes" in filters:
            attr_filters = filters["attributes"]
            for key, value in attr_filters.items():
                result = [e for e in result if e.attributes.get(key) == value]
        
        return result
    
    def _apply_relation_filters(
        self, 
        relations: List[Relation], 
        filters: Dict[str, Any]
    ) -> List[Relation]:
        """应用关系过滤器"""
        result = relations
        
        # 按类型过滤
        if "type" in filters:
            relation_type = filters["type"]
            if isinstance(relation_type, str):
                relation_type = RelationType(relation_type)
            result = [r for r in result if r.type == relation_type]
        
        # 按源实体过滤
        if "source_id" in filters:
            source_id = filters["source_id"]
            result = [r for r in result if r.source_id == source_id]
        
        # 按目标实体过滤
        if "target_id" in filters:
            target_id = filters["target_id"]
            result = [r for r in result if r.target_id == target_id]
        
        # 按置信度过滤
        if "min_confidence" in filters:
            min_conf = filters["min_confidence"]
            result = [r for r in result if r.confidence >= min_conf]
        
        # 按是否推理过滤
        if "is_inferred" in filters:
            is_inferred = filters["is_inferred"]
            result = [r for r in result if r.is_inferred == is_inferred]
        
        return result
    
    # ========== 高级查询方法 ==========
    
    def find_entities_by_name(
        self, 
        name: str, 
        fuzzy: bool = True,
        limit: int = 100
    ) -> List[Entity]:
        """
        按名称查找实体
        
        Args:
            name: 实体名称
            fuzzy: 是否模糊匹配
            limit: 结果数量限制
            
        Returns:
            实体列表
        """
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            filters={"name": name},
            limit=limit
        )
        
        result = self.execute(query)
        return result.entities
    
    def find_relations_between(
        self,
        source_id: str,
        target_id: str
    ) -> List[Relation]:
        """
        查找两个实体之间的所有关系
        
        Args:
            source_id: 源实体 ID
            target_id: 目标实体 ID
            
        Returns:
            关系列表
        """
        all_relations = list(self.graph_store.relation_index.values())
        
        return [
            r for r in all_relations
            if r.source_id == source_id and r.target_id == target_id
        ]
    
    def find_shortest_path(
        self,
        source_id: str,
        target_id: str
    ) -> Optional[List[str]]:
        """
        查找最短路径（BFS）
        
        Args:
            source_id: 源节点 ID
            target_id: 目标节点 ID
            
        Returns:
            最短路径（节点 ID 列表），如果不存在返回 None
        """
        if source_id not in self.graph_store.entity_index:
            return None
        if target_id not in self.graph_store.entity_index:
            return None
        
        # BFS
        queue = deque([(source_id, [source_id])])
        visited = {source_id}
        
        while queue:
            current, path = queue.popleft()
            
            if current == target_id:
                return path
            
            # 获取邻居
            neighbors = self.graph_store.get_neighbors(current, direction="out")
            
            for neighbor in neighbors:
                if neighbor.id not in visited:
                    visited.add(neighbor.id)
                    queue.append((neighbor.id, path + [neighbor.id]))
        
        return None
    
    def find_all_paths_dfs(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5
    ) -> List[List[str]]:
        """
        查找所有路径（DFS）
        
        Args:
            source_id: 源节点 ID
            target_id: 目标节点 ID
            max_depth: 最大深度
            
        Returns:
            所有路径列表
        """
        return self.graph_store.find_path(source_id, target_id, max_depth)
    
    def count_entities_by_type(self) -> Dict[str, int]:
        """
        统计各类型实体数量
        
        Returns:
            类型 -> 数量的字典
        """
        stats = self.graph_store.get_stats()
        return stats.get("entity_types", {})
    
    def count_relations_by_type(self) -> Dict[str, int]:
        """
        统计各类型关系数量
        
        Returns:
            类型 -> 数量的字典
        """
        stats = self.graph_store.get_stats()
        return stats.get("relation_types", {})
