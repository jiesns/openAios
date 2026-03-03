"""Unit tests for QueryEngine."""

import pytest
from aios.knowledge_graph.core.models import (
    Entity, Relation, EntityType, RelationType,
    GraphQuery, QueryType
)
from aios.knowledge_graph.storage.graph_store import GraphStore
from aios.knowledge_graph.query.query_engine import QueryEngine


class TestQueryEngine:
    """QueryEngine 单元测试"""
    
    @pytest.fixture
    def graph_store(self):
        """创建测试用的 GraphStore"""
        store = GraphStore()
        
        # 添加测试数据
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.95)
        e3 = Entity(id="e3", type=EntityType.TECHNOLOGY, name="Python", confidence=1.0)
        
        store.add_entity(e1)
        store.add_entity(e2)
        store.add_entity(e3)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e2", target_id="e3", type=RelationType.USES, confidence=0.95)
        
        store.add_relation(r1)
        store.add_relation(r2)
        
        return store
    
    @pytest.fixture
    def query_engine(self, graph_store):
        """创建测试用的 QueryEngine"""
        return QueryEngine(graph_store)
    
    def test_query_entities_all(self, query_engine):
        """测试查询所有实体"""
        query = GraphQuery(query_type=QueryType.ENTITY, limit=100)
        result = query_engine.execute(query)
        
        assert len(result.entities) == 3
        assert result.total_count == 3
        assert not result.has_more
    
    def test_query_entities_by_type(self, query_engine):
        """测试按类型查询实体"""
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            filters={"type": EntityType.PERSON},
            limit=100
        )
        result = query_engine.execute(query)
        
        assert len(result.entities) == 1
        assert result.entities[0].name == "Alice"
    
    def test_query_entities_by_name(self, query_engine):
        """测试按名称查询实体"""
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            filters={"name": "alice"},
            limit=100
        )
        result = query_engine.execute(query)
        
        assert len(result.entities) == 1
        assert result.entities[0].name == "Alice"
    
    def test_query_entities_by_confidence(self, query_engine):
        """测试按置信度查询实体"""
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            filters={"min_confidence": 0.95},
            limit=100
        )
        result = query_engine.execute(query)
        
        assert len(result.entities) == 2  # Google (0.95) 和 Python (1.0)
    
    def test_query_entities_pagination(self, query_engine):
        """测试实体分页"""
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            limit=2,
            offset=0
        )
        result = query_engine.execute(query)
        
        assert len(result.entities) == 2
        assert result.total_count == 3
        assert result.has_more
        
        # 第二页
        query.offset = 2
        result = query_engine.execute(query)
        assert len(result.entities) == 1
        assert not result.has_more
    
    def test_query_relations_all(self, query_engine):
        """测试查询所有关系"""
        query = GraphQuery(query_type=QueryType.RELATION, limit=100)
        result = query_engine.execute(query)
        
        assert len(result.relations) == 2
        assert result.total_count == 2
    
    def test_query_relations_by_type(self, query_engine):
        """测试按类型查询关系"""
        query = GraphQuery(
            query_type=QueryType.RELATION,
            filters={"type": RelationType.WORKS_ON},
            limit=100
        )
        result = query_engine.execute(query)
        
        assert len(result.relations) == 1
        assert result.relations[0].type == RelationType.WORKS_ON
    
    def test_query_relations_by_source(self, query_engine):
        """测试按源实体查询关系"""
        query = GraphQuery(
            query_type=QueryType.RELATION,
            filters={"source_id": "e1"},
            limit=100
        )
        result = query_engine.execute(query)
        
        assert len(result.relations) == 1
        assert result.relations[0].source_id == "e1"
    
    def test_query_path(self, query_engine):
        """测试路径查询"""
        query = GraphQuery(
            query_type=QueryType.PATH,
            filters={"source_id": "e1", "target_id": "e3", "max_depth": 5},
            limit=10
        )
        result = query_engine.execute(query)
        
        assert len(result.entities) > 0
        assert len(result.relations) > 0
    
    def test_query_path_missing_params(self, query_engine):
        """测试路径查询缺少参数"""
        query = GraphQuery(
            query_type=QueryType.PATH,
            filters={"source_id": "e1"},  # 缺少 target_id
            limit=10
        )
        
        with pytest.raises(ValueError, match="requires source_id and target_id"):
            query_engine.execute(query)
    
    def test_query_aggregate_count(self, query_engine):
        """测试聚合查询 - 计数"""
        query = GraphQuery(
            query_type=QueryType.AGGREGATE,
            filters={"type": "count"}
        )
        result = query_engine.execute(query)
        
        assert result.total_count == 5  # 3 entities + 2 relations
    
    def test_query_aggregate_stats(self, query_engine):
        """测试聚合查询 - 统计"""
        query = GraphQuery(
            query_type=QueryType.AGGREGATE,
            filters={"type": "stats"}
        )
        result = query_engine.execute(query)
        
        assert result.total_count == 5
    
    def test_find_entities_by_name(self, query_engine):
        """测试按名称查找实体"""
        entities = query_engine.find_entities_by_name("Alice")
        
        assert len(entities) == 1
        assert entities[0].name == "Alice"
    
    def test_find_relations_between(self, query_engine):
        """测试查找两个实体之间的关系"""
        relations = query_engine.find_relations_between("e1", "e2")
        
        assert len(relations) == 1
        assert relations[0].type == RelationType.WORKS_ON
    
    def test_find_shortest_path(self, query_engine):
        """测试查找最短路径"""
        path = query_engine.find_shortest_path("e1", "e3")
        
        assert path is not None
        assert path == ["e1", "e2", "e3"]
    
    def test_find_shortest_path_not_found(self, query_engine):
        """测试查找不存在的路径"""
        path = query_engine.find_shortest_path("e1", "nonexistent")
        
        assert path is None
    
    def test_find_all_paths_dfs(self, query_engine):
        """测试查找所有路径"""
        paths = query_engine.find_all_paths_dfs("e1", "e3", max_depth=5)
        
        assert len(paths) > 0
        assert ["e1", "e2", "e3"] in paths
    
    def test_count_entities_by_type(self, query_engine):
        """测试统计实体类型"""
        counts = query_engine.count_entities_by_type()
        
        assert counts["Person"] == 1
        assert counts["Organization"] == 1
        assert counts["Technology"] == 1
    
    def test_count_relations_by_type(self, query_engine):
        """测试统计关系类型"""
        counts = query_engine.count_relations_by_type()
        
        assert counts["WORKS_ON"] == 1
        assert counts["USES"] == 1
    
    def test_unknown_query_type(self, query_engine):
        """测试未知查询类型"""
        # 创建一个无效的查询类型
        query = GraphQuery(query_type=QueryType.ENTITY)
        query.query_type = "invalid"
        
        with pytest.raises(ValueError, match="Unknown query type"):
            query_engine.execute(query)
