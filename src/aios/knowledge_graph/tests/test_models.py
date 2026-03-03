"""Unit tests for data models."""

import pytest
from datetime import datetime

from aios.knowledge_graph.core.models import (
    Entity,
    Relation,
    GraphQuery,
    QueryResult,
    EntityType,
    RelationType,
    QueryType,
)


class TestEntity:
    """Tests for Entity model"""
    
    def test_create_entity(self):
        """Test creating a valid entity"""
        entity = Entity(
            id="test_id",
            type=EntityType.PERSON,
            name="张三",
            attributes={"age": 30},
            confidence=0.9
        )
        
        assert entity.id == "test_id"
        assert entity.type == EntityType.PERSON
        assert entity.name == "张三"
        assert entity.attributes["age"] == 30
        assert entity.confidence == 0.9
    
    def test_entity_confidence_validation(self):
        """Test entity confidence validation"""
        with pytest.raises(ValueError):
            Entity(
                id="test_id",
                type=EntityType.PERSON,
                name="张三",
                confidence=1.5  # Invalid: > 1.0
            )
        
        with pytest.raises(ValueError):
            Entity(
                id="test_id",
                type=EntityType.PERSON,
                name="张三",
                confidence=-0.1  # Invalid: < 0.0
            )
    
    def test_entity_name_validation(self):
        """Test entity name validation"""
        with pytest.raises(ValueError):
            Entity(
                id="test_id",
                type=EntityType.PERSON,
                name=""  # Invalid: empty name
            )
    
    def test_entity_generate_id(self):
        """Test entity ID generation"""
        id1 = Entity.generate_id()
        id2 = Entity.generate_id()
        
        assert id1.startswith("entity_")
        assert id2.startswith("entity_")
        assert id1 != id2  # IDs should be unique
    
    def test_entity_to_dict(self):
        """Test entity serialization to dict"""
        entity = Entity(
            id="test_id",
            type=EntityType.PERSON,
            name="张三",
            attributes={"age": 30},
            confidence=0.9
        )
        
        data = entity.to_dict()
        
        assert data["id"] == "test_id"
        assert data["type"] == "Person"
        assert data["name"] == "张三"
        assert data["attributes"]["age"] == 30
        assert data["confidence"] == 0.9
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_entity_from_dict(self):
        """Test entity deserialization from dict"""
        data = {
            "id": "test_id",
            "type": "Person",
            "name": "张三",
            "attributes": {"age": 30},
            "confidence": 0.9,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        
        entity = Entity.from_dict(data)
        
        assert entity.id == "test_id"
        assert entity.type == EntityType.PERSON
        assert entity.name == "张三"
        assert entity.attributes["age"] == 30
        assert entity.confidence == 0.9


class TestRelation:
    """Tests for Relation model"""
    
    def test_create_relation(self):
        """Test creating a valid relation"""
        relation = Relation(
            id="test_rel_id",
            source_id="entity_1",
            target_id="entity_2",
            type=RelationType.WORKS_ON,
            confidence=0.8
        )
        
        assert relation.id == "test_rel_id"
        assert relation.source_id == "entity_1"
        assert relation.target_id == "entity_2"
        assert relation.type == RelationType.WORKS_ON
        assert relation.confidence == 0.8
        assert relation.is_inferred is False
    
    def test_relation_confidence_validation(self):
        """Test relation confidence validation"""
        with pytest.raises(ValueError):
            Relation(
                id="test_rel_id",
                source_id="entity_1",
                target_id="entity_2",
                type=RelationType.WORKS_ON,
                confidence=2.0  # Invalid: > 1.0
            )
    
    def test_relation_id_validation(self):
        """Test relation ID validation"""
        with pytest.raises(ValueError):
            Relation(
                id="test_rel_id",
                source_id="",  # Invalid: empty source_id
                target_id="entity_2",
                type=RelationType.WORKS_ON
            )
        
        with pytest.raises(ValueError):
            Relation(
                id="test_rel_id",
                source_id="entity_1",
                target_id="",  # Invalid: empty target_id
                type=RelationType.WORKS_ON
            )
    
    def test_relation_generate_id(self):
        """Test relation ID generation"""
        id1 = Relation.generate_id()
        id2 = Relation.generate_id()
        
        assert id1.startswith("relation_")
        assert id2.startswith("relation_")
        assert id1 != id2  # IDs should be unique
    
    def test_relation_to_dict(self):
        """Test relation serialization to dict"""
        relation = Relation(
            id="test_rel_id",
            source_id="entity_1",
            target_id="entity_2",
            type=RelationType.WORKS_ON,
            confidence=0.8,
            is_inferred=True
        )
        
        data = relation.to_dict()
        
        assert data["id"] == "test_rel_id"
        assert data["source_id"] == "entity_1"
        assert data["target_id"] == "entity_2"
        assert data["type"] == "WORKS_ON"
        assert data["confidence"] == 0.8
        assert data["is_inferred"] is True
        assert "created_at" in data
    
    def test_relation_from_dict(self):
        """Test relation deserialization from dict"""
        data = {
            "id": "test_rel_id",
            "source_id": "entity_1",
            "target_id": "entity_2",
            "type": "WORKS_ON",
            "confidence": 0.8,
            "is_inferred": True,
            "created_at": datetime.now().isoformat(),
        }
        
        relation = Relation.from_dict(data)
        
        assert relation.id == "test_rel_id"
        assert relation.source_id == "entity_1"
        assert relation.target_id == "entity_2"
        assert relation.type == RelationType.WORKS_ON
        assert relation.confidence == 0.8
        assert relation.is_inferred is True


class TestGraphQuery:
    """Tests for GraphQuery model"""
    
    def test_create_query(self):
        """Test creating a valid query"""
        query = GraphQuery(
            query_type=QueryType.ENTITY,
            filters={"type": "Person"},
            limit=50,
            offset=10
        )
        
        assert query.query_type == QueryType.ENTITY
        assert query.filters["type"] == "Person"
        assert query.limit == 50
        assert query.offset == 10
    
    def test_query_limit_validation(self):
        """Test query limit validation"""
        with pytest.raises(ValueError):
            GraphQuery(
                query_type=QueryType.ENTITY,
                limit=-1  # Invalid: negative limit
            )
    
    def test_query_offset_validation(self):
        """Test query offset validation"""
        with pytest.raises(ValueError):
            GraphQuery(
                query_type=QueryType.ENTITY,
                offset=-1  # Invalid: negative offset
            )


class TestQueryResult:
    """Tests for QueryResult model"""
    
    def test_create_query_result(self):
        """Test creating a query result"""
        entity = Entity(
            id="test_id",
            type=EntityType.PERSON,
            name="张三"
        )
        
        relation = Relation(
            id="test_rel_id",
            source_id="entity_1",
            target_id="entity_2",
            type=RelationType.WORKS_ON
        )
        
        result = QueryResult(
            entities=[entity],
            relations=[relation],
            total_count=1,
            has_more=False
        )
        
        assert len(result.entities) == 1
        assert len(result.relations) == 1
        assert result.total_count == 1
        assert result.has_more is False
    
    def test_query_result_to_dict(self):
        """Test query result serialization"""
        entity = Entity(
            id="test_id",
            type=EntityType.PERSON,
            name="张三"
        )
        
        result = QueryResult(
            entities=[entity],
            relations=[],
            total_count=1,
            has_more=False
        )
        
        data = result.to_dict()
        
        assert len(data["entities"]) == 1
        assert len(data["relations"]) == 0
        assert data["total_count"] == 1
        assert data["has_more"] is False
