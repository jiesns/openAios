"""Unit tests for GraphStore."""

import json
import tempfile
from pathlib import Path
import pytest
from datetime import datetime

from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.storage.graph_store import GraphStore


class TestGraphStore:
    """GraphStore 单元测试"""
    
    @pytest.fixture
    def graph_store(self):
        """创建测试用的 GraphStore 实例"""
        return GraphStore()
    
    @pytest.fixture
    def sample_entities(self):
        """创建示例实体"""
        return [
            Entity(
                id="e1",
                type=EntityType.PERSON,
                name="Alice",
                attributes={"role": "developer"},
                confidence=0.9
            ),
            Entity(
                id="e2",
                type=EntityType.PROJECT,
                name="AIOS",
                attributes={"status": "active"},
                confidence=0.95
            ),
            Entity(
                id="e3",
                type=EntityType.TECHNOLOGY,
                name="Python",
                attributes={"version": "3.9"},
                confidence=1.0
            )
        ]
    
    @pytest.fixture
    def sample_relations(self, sample_entities):
        """创建示例关系"""
        return [
            Relation(
                id="r1",
                source_id="e1",
                target_id="e2",
                type=RelationType.WORKS_ON,
                confidence=0.9
            ),
            Relation(
                id="r2",
                source_id="e2",
                target_id="e3",
                type=RelationType.USES,
                confidence=0.95
            )
        ]
    
    def test_add_entity(self, graph_store, sample_entities):
        """测试添加实体"""
        entity = sample_entities[0]
        graph_store.add_entity(entity)
        
        # 验证实体已添加
        assert entity.id in graph_store.entity_index
        assert entity.id in graph_store.entity_type_index[EntityType.PERSON]
        assert graph_store.graph.has_node(entity.id)
    
    def test_add_multiple_entities(self, graph_store, sample_entities):
        """测试添加多个实体"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        assert len(graph_store.entity_index) == 3
        assert len(graph_store.entity_type_index[EntityType.PERSON]) == 1
        assert len(graph_store.entity_type_index[EntityType.PROJECT]) == 1
        assert len(graph_store.entity_type_index[EntityType.TECHNOLOGY]) == 1

    def test_add_relation(self, graph_store, sample_entities, sample_relations):
        """测试添加关系"""
        # 先添加实体
        for entity in sample_entities[:2]:
            graph_store.add_entity(entity)
        
        # 添加关系
        relation = sample_relations[0]
        graph_store.add_relation(relation)
        
        # 验证关系已添加
        assert relation.id in graph_store.relation_index
        assert relation.id in graph_store.relation_type_index[RelationType.WORKS_ON]
        assert graph_store.graph.has_edge(relation.source_id, relation.target_id)
    
    def test_add_relation_missing_entity(self, graph_store, sample_relations):
        """测试添加关系时缺少实体"""
        relation = sample_relations[0]
        
        with pytest.raises(ValueError, match="Source entity .* not found"):
            graph_store.add_relation(relation)
    
    def test_get_entity(self, graph_store, sample_entities):
        """测试获取实体"""
        entity = sample_entities[0]
        graph_store.add_entity(entity)
        
        retrieved = graph_store.get_entity(entity.id)
        assert retrieved is not None
        assert retrieved.id == entity.id
        assert retrieved.name == entity.name
    
    def test_get_entity_not_found(self, graph_store):
        """测试获取不存在的实体"""
        result = graph_store.get_entity("nonexistent")
        assert result is None
    
    def test_get_relation(self, graph_store, sample_entities, sample_relations):
        """测试获取关系"""
        for entity in sample_entities[:2]:
            graph_store.add_entity(entity)
        
        relation = sample_relations[0]
        graph_store.add_relation(relation)
        
        retrieved = graph_store.get_relation(relation.id)
        assert retrieved is not None
        assert retrieved.id == relation.id
        assert retrieved.source_id == relation.source_id
    
    def test_get_entities_by_type(self, graph_store, sample_entities):
        """测试按类型获取实体"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        persons = graph_store.get_entities_by_type(EntityType.PERSON)
        assert len(persons) == 1
        assert persons[0].name == "Alice"
        
        projects = graph_store.get_entities_by_type(EntityType.PROJECT)
        assert len(projects) == 1
        assert projects[0].name == "AIOS"
    
    def test_get_relations_by_type(self, graph_store, sample_entities, sample_relations):
        """测试按类型获取关系"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        works_on = graph_store.get_relations_by_type(RelationType.WORKS_ON)
        assert len(works_on) == 1
        assert works_on[0].id == "r1"
        
        uses = graph_store.get_relations_by_type(RelationType.USES)
        assert len(uses) == 1
        assert uses[0].id == "r2"
    
    def test_get_neighbors_out(self, graph_store, sample_entities, sample_relations):
        """测试获取出边邻居"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # e1 -> e2
        neighbors = graph_store.get_neighbors("e1", direction="out")
        assert len(neighbors) == 1
        assert neighbors[0].id == "e2"
    
    def test_get_neighbors_in(self, graph_store, sample_entities, sample_relations):
        """测试获取入边邻居"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # e1 -> e2
        neighbors = graph_store.get_neighbors("e2", direction="in")
        assert len(neighbors) == 1
        assert neighbors[0].id == "e1"
    
    def test_get_neighbors_both(self, graph_store, sample_entities, sample_relations):
        """测试获取双向邻居"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # e1 -> e2 -> e3
        neighbors = graph_store.get_neighbors("e2", direction="both")
        assert len(neighbors) == 2
        neighbor_ids = {n.id for n in neighbors}
        assert neighbor_ids == {"e1", "e3"}
    
    def test_get_neighbors_with_type_filter(self, graph_store, sample_entities, sample_relations):
        """测试按关系类型过滤邻居"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        neighbors = graph_store.get_neighbors("e1", relation_type=RelationType.WORKS_ON, direction="out")
        assert len(neighbors) == 1
        assert neighbors[0].id == "e2"
        
        # 使用不匹配的类型
        neighbors = graph_store.get_neighbors("e1", relation_type=RelationType.USES, direction="out")
        assert len(neighbors) == 0
    
    def test_find_path(self, graph_store, sample_entities, sample_relations):
        """测试路径查找"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # e1 -> e2 -> e3
        paths = graph_store.find_path("e1", "e3")
        assert len(paths) > 0
        assert paths[0] == ["e1", "e2", "e3"]
    
    def test_find_path_no_path(self, graph_store, sample_entities):
        """测试查找不存在的路径"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        # 没有添加关系，所以没有路径
        paths = graph_store.find_path("e1", "e3")
        assert len(paths) == 0
    
    def test_update_entity(self, graph_store, sample_entities):
        """测试更新实体"""
        entity = sample_entities[0]
        graph_store.add_entity(entity)
        
        # 更新实体
        graph_store.update_entity("e1", {
            "name": "Alice Smith",
            "attributes": {"role": "senior developer"},
            "confidence": 0.95
        })
        
        updated = graph_store.get_entity("e1")
        assert updated.name == "Alice Smith"
        assert updated.attributes["role"] == "senior developer"
        assert updated.confidence == 0.95
    
    def test_update_entity_not_found(self, graph_store):
        """测试更新不存在的实体"""
        with pytest.raises(ValueError, match="Entity .* not found"):
            graph_store.update_entity("nonexistent", {"name": "Test"})
    
    def test_delete_entity(self, graph_store, sample_entities, sample_relations):
        """测试删除实体"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # 删除 e2，应该同时删除相关的关系
        graph_store.delete_entity("e2")
        
        assert "e2" not in graph_store.entity_index
        assert "e2" not in graph_store.entity_type_index[EntityType.PROJECT]
        assert not graph_store.graph.has_node("e2")
        
        # 相关关系也应该被删除
        assert "r1" not in graph_store.relation_index
        assert "r2" not in graph_store.relation_index
    
    def test_delete_relation(self, graph_store, sample_entities, sample_relations):
        """测试删除关系"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        graph_store.delete_relation("r1")
        
        assert "r1" not in graph_store.relation_index
        assert "r1" not in graph_store.relation_type_index[RelationType.WORKS_ON]
        assert not graph_store.graph.has_edge("e1", "e2")
    
    def test_get_stats(self, graph_store, sample_entities, sample_relations):
        """测试获取统计信息"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        stats = graph_store.get_stats()
        
        assert stats["entity_count"] == 3
        assert stats["relation_count"] == 2
        assert stats["entity_types"]["Person"] == 1
        assert stats["entity_types"]["Project"] == 1
        assert stats["entity_types"]["Technology"] == 1
        assert stats["relation_types"]["WORKS_ON"] == 1
        assert stats["relation_types"]["USES"] == 1
        assert stats["isolated_nodes"] == 0  # e1 -> e2 -> e3 都有连接
    
    def test_to_json(self, graph_store, sample_entities, sample_relations):
        """测试序列化为 JSON"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        data = graph_store.to_json()
        
        assert "entities" in data
        assert "relations" in data
        assert len(data["entities"]) == 3
        assert len(data["relations"]) == 2
    
    def test_from_json(self, graph_store, sample_entities, sample_relations):
        """测试从 JSON 反序列化"""
        # 创建 JSON 数据
        data = {
            "entities": [e.to_dict() for e in sample_entities],
            "relations": [r.to_dict() for r in sample_relations]
        }
        
        graph_store.from_json(data)
        
        assert len(graph_store.entity_index) == 3
        assert len(graph_store.relation_index) == 2
        assert graph_store.get_entity("e1").name == "Alice"
        assert graph_store.get_relation("r1").type == RelationType.WORKS_ON
    
    def test_persistence_save_load(self, sample_entities, sample_relations):
        """测试持久化保存和加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test_graph.db"
            
            # 创建并保存
            store1 = GraphStore(persist_path=str(db_path))
            for entity in sample_entities:
                store1.add_entity(entity)
            for relation in sample_relations:
                store1.add_relation(relation)
            
            store1.save()
            
            # 加载到新实例
            store2 = GraphStore(persist_path=str(db_path))
            
            assert len(store2.entity_index) == 3
            assert len(store2.relation_index) == 2
            assert store2.get_entity("e1").name == "Alice"
            assert store2.get_relation("r1").type == RelationType.WORKS_ON
    
    def test_persistence_auto_load(self, sample_entities, sample_relations):
        """测试自动加载持久化数据"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test_graph.db"
            
            # 创建并保存
            store1 = GraphStore(persist_path=str(db_path))
            for entity in sample_entities:
                store1.add_entity(entity)
            for relation in sample_relations:
                store1.add_relation(relation)
            store1.save()
            
            # 创建新实例时自动加载
            store2 = GraphStore(persist_path=str(db_path))
            
            assert len(store2.entity_index) == 3
            assert len(store2.relation_index) == 2
    
    def test_empty_graph_stats(self, graph_store):
        """测试空图的统计信息"""
        stats = graph_store.get_stats()
        
        assert stats["entity_count"] == 0
        assert stats["relation_count"] == 0
        assert stats["isolated_nodes"] == 0
    
    def test_json_roundtrip(self, graph_store, sample_entities, sample_relations):
        """测试 JSON 序列化往返"""
        for entity in sample_entities:
            graph_store.add_entity(entity)
        for relation in sample_relations:
            graph_store.add_relation(relation)
        
        # 序列化
        json_data = graph_store.to_json()
        json_str = json.dumps(json_data)
        
        # 反序列化
        new_store = GraphStore()
        new_store.from_json(json.loads(json_str))
        
        # 验证数据一致
        assert len(new_store.entity_index) == len(graph_store.entity_index)
        assert len(new_store.relation_index) == len(graph_store.relation_index)
        
        for entity_id in graph_store.entity_index:
            original = graph_store.get_entity(entity_id)
            restored = new_store.get_entity(entity_id)
            assert original.name == restored.name
            assert original.type == restored.type
