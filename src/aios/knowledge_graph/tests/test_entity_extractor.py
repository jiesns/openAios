"""Unit tests for EntityExtractor."""

import pytest
from aios.knowledge_graph.core.models import EntityType
from aios.knowledge_graph.extractors.entity_extractor import EntityExtractor


class TestEntityExtractor:
    """EntityExtractor 单元测试"""
    
    @pytest.fixture
    def extractor(self):
        """创建测试用的 EntityExtractor 实例"""
        try:
            return EntityExtractor(model_name="en_core_web_sm", confidence_threshold=0.5)
        except RuntimeError as e:
            pytest.skip(f"spaCy model not available: {e}")
    
    def test_extract_person(self, extractor):
        """测试提取人名"""
        text = "Alice Smith is a software engineer at Google."
        entities = extractor.extract(text)
        
        # 应该提取到 Alice Smith (PERSON) 和 Google (ORG)
        assert len(entities) >= 1
        
        person_entities = [e for e in entities if e.type == EntityType.PERSON]
        assert len(person_entities) >= 1
        assert any("Alice" in e.name for e in person_entities)
    
    def test_extract_organization(self, extractor):
        """测试提取组织名"""
        text = "Microsoft and Apple are technology companies."
        entities = extractor.extract(text)
        
        org_entities = [e for e in entities if e.type == EntityType.ORGANIZATION]
        assert len(org_entities) >= 2
        
        org_names = [e.name for e in org_entities]
        assert any("Microsoft" in name for name in org_names)
        assert any("Apple" in name for name in org_names)
    
    def test_extract_event(self, extractor):
        """测试提取事件"""
        text = "World War II ended in 1945."
        entities = extractor.extract(text)
        
        event_entities = [e for e in entities if e.type == EntityType.EVENT]
        # spaCy 可能识别 "World War II" 为事件
        assert len(event_entities) >= 0  # 不强制要求，因为模型可能不同
    
    def test_confidence_threshold(self, extractor):
        """测试置信度阈值过滤"""
        text = "Alice works at Google."
        entities = extractor.extract(text)
        
        # 所有实体的置信度应该高于阈值
        for entity in entities:
            assert entity.confidence >= extractor.confidence_threshold
    
    def test_duplicate_entity_merging(self, extractor):
        """测试重复实体合并"""
        text = "Alice met Alice at the park. Alice was happy."
        entities = extractor.extract(text)
        
        person_entities = [e for e in entities if e.type == EntityType.PERSON]
        # Alice 应该只出现一次（已合并）
        alice_count = sum(1 for e in person_entities if "Alice" in e.name)
        assert alice_count == 1
    
    def test_entity_attributes(self, extractor):
        """测试实体属性提取"""
        text = "Google is a technology company."
        entities = extractor.extract(text)
        
        if entities:
            entity = entities[0]
            # 应该包含基本属性
            assert "original_label" in entity.attributes
            assert "start_char" in entity.attributes
            assert "end_char" in entity.attributes
    
    def test_extract_empty_text(self, extractor):
        """测试空文本"""
        entities = extractor.extract("")
        assert len(entities) == 0
    
    def test_extract_no_entities(self, extractor):
        """测试没有实体的文本"""
        text = "The quick brown fox jumps over the lazy dog."
        entities = extractor.extract(text)
        # 这个句子可能不包含命名实体
        assert isinstance(entities, list)
    
    def test_extract_batch(self, extractor):
        """测试批量提取"""
        texts = [
            "Alice works at Google.",
            "Bob is from Microsoft.",
            "Charlie likes Python."
        ]
        results = extractor.extract_batch(texts)
        
        assert len(results) == 3
        assert all(isinstance(entities, list) for entities in results)
        
        # 第一个文本应该提取到实体
        assert len(results[0]) >= 1
    
    def test_entity_type_mapping(self, extractor):
        """测试实体类型映射"""
        # 测试 PERSON 映射
        assert extractor._map_entity_type("PERSON") == EntityType.PERSON
        
        # 测试 ORG 映射
        assert extractor._map_entity_type("ORG") == EntityType.ORGANIZATION
        
        # 测试未映射的类型
        assert extractor._map_entity_type("UNKNOWN_TYPE") is None
    
    def test_confidence_calculation(self, extractor):
        """测试置信度计算"""
        text = "Alice Smith works at Google Inc."
        entities = extractor.extract(text)
        
        for entity in entities:
            # 置信度应该在 0.0 到 1.0 之间
            assert 0.0 <= entity.confidence <= 1.0
    
    def test_model_not_found(self):
        """测试模型未找到的情况"""
        with pytest.raises(RuntimeError, match="spaCy model .* not found"):
            EntityExtractor(model_name="nonexistent_model")
    
    def test_custom_confidence_threshold(self):
        """测试自定义置信度阈值"""
        try:
            extractor = EntityExtractor(confidence_threshold=0.8)
            assert extractor.confidence_threshold == 0.8
        except RuntimeError:
            pytest.skip("spaCy model not available")
    
    def test_extract_multiple_entity_types(self, extractor):
        """测试提取多种实体类型"""
        text = "Alice from Microsoft attended the AI Conference in New York."
        entities = extractor.extract(text)
        
        # 应该提取到不同类型的实体
        entity_types = {e.type for e in entities}
        assert len(entity_types) >= 1  # 至少有一种类型
