"""Unit tests for KnowledgeGraphManager."""

import pytest
import tempfile
from pathlib import Path

from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.core.manager import KnowledgeGraphManager


class TestKnowledgeGraphManager:
    """KnowledgeGraphManager 单元测试"""
    
    @pytest.fixture
    def manager(self):
        """创建测试用的 KnowledgeGraphManager 实例"""
        return KnowledgeGraphManager(auto_save=False, enable_extraction=False)
    
    @pytest.fixture
    def sample_entity(self):
        """创建示例实体"""
        return Entity(
            id="e1",
            type=EntityType.PERSON,
            name="Alice",
            confidence=0.9
        )
    
    @pytest.fixture
    def sample_relation(self):
        """创建示例关系"""
        return Relation(
            id="r1",
            source_id="e1",
            target_id="e2",
            type=RelationType.WORKS_ON,
            confidence=0.9
        )
    
    def test_add_entity(self, manager, sample_entity):
        """测试添加实体"""
        manager.add_entity(sample_entity)
        
        retrieved = manager.get_entity("e1")
        assert retrieved is not None
        assert retrieved.name == "Alice"
    
    def test_get_entity_not_found(self, manager):
        """测试获取不存在的实体"""
        result = manager.get_entity("nonexistent")
        assert result is None
    
    def test_update_entity(self, manager, sample_entity):
        """测试更新实体"""
        manager.add_entity(sample_entity)
        
        manager.update_entity("e1", {"name": "Alice Smith", "confidence": 0.95})
        
        updated = manager.get_entity("e1")
        assert updated.name == "Alice Smith"
        assert updated.confidence == 0.95
    
    def test_delete_entity(self, manager, sample_entity):
        """测试删除实体"""
        manager.add_entity(sample_entity)
        manager.delete_entity("e1")
        
        assert manager.get_entity("e1") is None
    
    def test_get_entities_by_type(self, manager):
        """测试按类型获取实体"""
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.PERSON, name="Bob", confidence=0.9)
        e3 = Entity(id="e3", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_entity(e3)
        
        persons = manager.get_entities_by_type(EntityType.PERSON)
        assert len(persons) == 2
        
        orgs = manager.get_entities_by_type(EntityType.ORGANIZATION)
        assert len(orgs) == 1
    
    def test_add_relation(self, manager, sample_entity, sample_relation):
        """测试添加关系"""
        e1 = sample_entity
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_relation(sample_relation)
        
        retrieved = manager.get_relation("r1")
        assert retrieved is not None
        assert retrieved.type == RelationType.WORKS_ON
    
    def test_delete_relation(self, manager, sample_entity, sample_relation):
        """测试删除关系"""
        e1 = sample_entity
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_relation(sample_relation)
        
        manager.delete_relation("r1")
        assert manager.get_relation("r1") is None
    
    def test_get_relations_by_type(self, manager):
        """测试按类型获取关系"""
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e1", target_id="e2", type=RelationType.USES, confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_relation(r1)
        manager.add_relation(r2)
        
        works_on = manager.get_relations_by_type(RelationType.WORKS_ON)
        assert len(works_on) == 1
        
        uses = manager.get_relations_by_type(RelationType.USES)
        assert len(uses) == 1
    
    def test_get_neighbors(self, manager):
        """测试获取邻居节点"""
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        e3 = Entity(id="e3", type=EntityType.TECHNOLOGY, name="Python", confidence=0.9)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e1", target_id="e3", type=RelationType.USES, confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_entity(e3)
        manager.add_relation(r1)
        manager.add_relation(r2)
        
        neighbors = manager.get_neighbors("e1", direction="out")
        assert len(neighbors) == 2
    
    def test_find_path(self, manager):
        """测试路径查找"""
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        e3 = Entity(id="e3", type=EntityType.TECHNOLOGY, name="Python", confidence=0.9)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e2", target_id="e3", type=RelationType.USES, confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_entity(e3)
        manager.add_relation(r1)
        manager.add_relation(r2)
        
        paths = manager.find_path("e1", "e3")
        assert len(paths) > 0
        assert paths[0] == ["e1", "e2", "e3"]
    
    def test_get_stats(self, manager):
        """测试获取统计信息"""
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.9)
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_relation(r1)
        
        stats = manager.get_stats()
        assert stats["entity_count"] == 2
        assert stats["relation_count"] == 1
    
    def test_to_dict_from_dict(self, manager, sample_entity):
        """测试导出和导入"""
        manager.add_entity(sample_entity)
        
        data = manager.to_dict()
        assert "entities" in data
        assert len(data["entities"]) == 1
        
        # 创建新管理器并导入
        new_manager = KnowledgeGraphManager(auto_save=False, enable_extraction=False)
        new_manager.from_dict(data)
        
        retrieved = new_manager.get_entity("e1")
        assert retrieved is not None
        assert retrieved.name == "Alice"
    
    def test_export_import_file(self, manager, sample_entity):
        """测试文件导出和导入"""
        manager.add_entity(sample_entity)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "graph.json"
            
            manager.export_to_file(str(file_path))
            assert file_path.exists()
            
            new_manager = KnowledgeGraphManager(auto_save=False, enable_extraction=False)
            new_manager.import_from_file(str(file_path))
            
            retrieved = new_manager.get_entity("e1")
            assert retrieved is not None
            assert retrieved.name == "Alice"
    
    def test_clear(self, manager, sample_entity):
        """测试清空图谱"""
        manager.add_entity(sample_entity)
        assert manager.get_stats()["entity_count"] == 1
        
        manager.clear()
        assert manager.get_stats()["entity_count"] == 0
    
    def test_persistence(self, sample_entity):
        """测试持久化"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "graph.db"
            
            # 创建管理器并添加数据
            manager1 = KnowledgeGraphManager(persist_path=str(db_path), auto_save=True, enable_extraction=False)
            manager1.add_entity(sample_entity)
            
            # 创建新管理器并加载
            manager2 = KnowledgeGraphManager(persist_path=str(db_path), enable_extraction=False)
            retrieved = manager2.get_entity("e1")
            assert retrieved is not None
            assert retrieved.name == "Alice"
    
    def test_extract_from_text_disabled(self, manager):
        """测试提取功能未启用时的错误"""
        with pytest.raises(RuntimeError, match="Knowledge extraction is not enabled"):
            manager.extract_from_text("Alice works at Google.")
    
    def test_extract_from_text_enabled(self):
        """测试从文本提取知识"""
        try:
            manager = KnowledgeGraphManager(auto_save=False, enable_extraction=True)
            
            if not manager.enable_extraction:
                pytest.skip("spaCy model not available")
            
            entities, relations = manager.extract_from_text("Alice works at Google.")
            
            assert isinstance(entities, list)
            assert isinstance(relations, list)
            
            # 实体应该已添加到图谱
            stats = manager.get_stats()
            assert stats["entity_count"] >= len(entities)
        except RuntimeError:
            pytest.skip("spaCy model not available")
