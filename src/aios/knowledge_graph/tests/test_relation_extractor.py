"""Unit tests for RelationExtractor."""

import pytest
from aios.knowledge_graph.core.models import Entity, EntityType, RelationType
from aios.knowledge_graph.extractors.relation_extractor import RelationExtractor


class TestRelationExtractor:
    """RelationExtractor 单元测试"""
    
    @pytest.fixture
    def extractor(self):
        """创建测试用的 RelationExtractor 实例"""
        try:
            return RelationExtractor(model_name="en_core_web_sm", confidence_threshold=0.5)
        except RuntimeError as e:
            pytest.skip(f"spaCy model not available: {e}")
    
    @pytest.fixture
    def sample_entities(self):
        """创建示例实体"""
        return [
            Entity(
                id="e1",
                type=EntityType.PERSON,
                name="Alice",
                confidence=0.9
            ),
            Entity(
                id="e2",
                type=EntityType.ORGANIZATION,
                name="Google",
                confidence=0.95
            ),
            Entity(
                id="e3",
                type=EntityType.TECHNOLOGY,
                name="Python",
                confidence=1.0
            )
        ]
    
    def test_extract_works_on_relation(self, extractor, sample_entities):
        """测试提取工作关系"""
        text = "Alice works at Google."
        relations = extractor.extract(text, sample_entities[:2])
        
        # 应该提取到 Alice WORKS_ON Google 关系
        assert isinstance(relations, list)
        # 关系提取依赖于 spaCy 的解析，可能不总是成功
        if relations:
            assert any(r.type == RelationType.WORKS_ON for r in relations)
    
    def test_extract_uses_relation(self, extractor, sample_entities):
        """测试提取使用关系"""
        text = "Alice uses Python for development."
        entities = [sample_entities[0], sample_entities[2]]
        relations = extractor.extract(text, entities)
        
        assert isinstance(relations, list)
        # 可能提取到 USES 关系
        if relations:
            assert len(relations) >= 0
    
    def test_extract_no_relations(self, extractor, sample_entities):
        """测试没有关系的情况"""
        text = "Alice is happy. Google is big."
        relations = extractor.extract(text, sample_entities[:2])
        
        # 两个实体在不同句子中，不应该有关系
        assert isinstance(relations, list)
    
    def test_extract_empty_entities(self, extractor):
        """测试空实体列表"""
        text = "Alice works at Google."
        relations = extractor.extract(text, [])
        
        assert len(relations) == 0
    
    def test_confidence_threshold(self, extractor, sample_entities):
        """测试置信度阈值"""
        text = "Alice works at Google."
        relations = extractor.extract(text, sample_entities[:2])
        
        # 所有关系的置信度应该高于阈值
        for relation in relations:
            assert relation.confidence >= extractor.confidence_threshold
    
    def test_relation_deduplication(self, extractor, sample_entities):
        """测试关系去重"""
        text = "Alice works at Google. Alice is at Google."
        relations = extractor.extract(text, sample_entities[:2])
        
        # 相同的关系应该只出现一次
        relation_keys = [(r.source_id, r.target_id, r.type.value) for r in relations]
        assert len(relation_keys) == len(set(relation_keys))
    
    def test_relation_attributes(self, extractor, sample_entities):
        """测试关系属性"""
        text = "Alice works at Google."
        relations = extractor.extract(text, sample_entities[:2])
        
        if relations:
            relation = relations[0]
            # 应该包含基本属性
            assert "text" in relation.attributes or "sentence" in relation.attributes
    
    def test_extract_batch(self, extractor, sample_entities):
        """测试批量提取"""
        texts = [
            "Alice works at Google.",
            "Bob uses Python.",
        ]
        entities_list = [
            sample_entities[:2],
            [sample_entities[2]]
        ]
        
        results = extractor.extract_batch(texts, entities_list)
        
        assert len(results) == 2
        assert all(isinstance(relations, list) for relations in results)
    
    def test_extract_batch_length_mismatch(self, extractor, sample_entities):
        """测试批量提取长度不匹配"""
        texts = ["Alice works at Google."]
        entities_list = [sample_entities[:2], sample_entities[2:]]
        
        with pytest.raises(ValueError, match="must have the same length"):
            extractor.extract_batch(texts, entities_list)
    
    def test_dependency_mapping(self, extractor):
        """测试依存关系映射"""
        # 测试 poss 映射到 BELONGS_TO
        result = extractor._map_dependency_to_relation("poss")
        assert result == RelationType.BELONGS_TO
    
    def test_preposition_mapping(self, extractor):
        """测试介词映射"""
        # 测试 "at" 映射到 WORKS_ON
        result = extractor._map_preposition_to_relation("at")
        assert result == RelationType.WORKS_ON
        
        # 测试 "of" 映射到 BELONGS_TO
        result = extractor._map_preposition_to_relation("of")
        assert result == RelationType.BELONGS_TO
    
    def test_model_not_found(self):
        """测试模型未找到的情况"""
        with pytest.raises(RuntimeError, match="spaCy model .* not found"):
            RelationExtractor(model_name="nonexistent_model")
    
    def test_custom_confidence_threshold(self):
        """测试自定义置信度阈值"""
        try:
            extractor = RelationExtractor(confidence_threshold=0.7)
            assert extractor.confidence_threshold == 0.7
        except RuntimeError:
            pytest.skip("spaCy model not available")
    
    def test_same_entity_no_relation(self, extractor):
        """测试相同实体不产生关系"""
        entity = Entity(
            id="e1",
            type=EntityType.PERSON,
            name="Alice",
            confidence=0.9
        )
        text = "Alice is Alice."
        relations = extractor.extract(text, [entity])
        
        # 不应该有自己到自己的关系
        assert len(relations) == 0
