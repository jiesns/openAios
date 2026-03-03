"""Integration tests for ExtractionPipeline."""

import pytest
import asyncio
from aios.knowledge_graph.extractors.extraction_pipeline import ExtractionPipeline


class TestExtractionPipeline:
    """ExtractionPipeline 集成测试"""
    
    @pytest.fixture
    def pipeline(self):
        """创建测试用的 ExtractionPipeline 实例"""
        try:
            return ExtractionPipeline(
                model_name="en_core_web_sm",
                entity_confidence_threshold=0.5,
                relation_confidence_threshold=0.5
            )
        except RuntimeError as e:
            pytest.skip(f"spaCy model not available: {e}")
    
    def test_extract_basic(self, pipeline):
        """测试基本提取功能"""
        text = "Alice works at Google and uses Python."
        entities, relations = pipeline.extract(text)
        
        # 应该提取到实体
        assert len(entities) >= 1
        assert isinstance(entities, list)
        assert isinstance(relations, list)
    
    def test_extract_with_preprocessing(self, pipeline):
        """测试带预处理的提取"""
        text = "  Alice   works  at   Google.  "
        entities, relations = pipeline.extract(text, preprocess=True)
        
        assert isinstance(entities, list)
        assert isinstance(relations, list)
    
    def test_extract_without_preprocessing(self, pipeline):
        """测试不预处理的提取"""
        text = "Alice works at Google."
        entities, relations = pipeline.extract(text, preprocess=False)
        
        assert isinstance(entities, list)
        assert isinstance(relations, list)
    
    def test_extract_empty_text(self, pipeline):
        """测试空文本"""
        entities, relations = pipeline.extract("")
        
        assert len(entities) == 0
        assert len(relations) == 0
    
    def test_extract_batch(self, pipeline):
        """测试批量提取"""
        texts = [
            "Alice works at Google.",
            "Bob uses Python for development.",
            "Charlie is from Microsoft."
        ]
        
        results = pipeline.extract_batch(texts)
        
        assert len(results) == 3
        assert all(isinstance(r, tuple) for r in results)
        assert all(len(r) == 2 for r in results)
        
        # 每个结果应该包含实体和关系列表
        for entities, relations in results:
            assert isinstance(entities, list)
            assert isinstance(relations, list)
    
    def test_extract_batch_empty(self, pipeline):
        """测试空批量提取"""
        results = pipeline.extract_batch([])
        assert len(results) == 0
    
    @pytest.mark.asyncio
    async def test_extract_async(self, pipeline):
        """测试异步提取"""
        text = "Alice works at Google."
        entities, relations = await pipeline.extract_async(text)
        
        assert isinstance(entities, list)
        assert isinstance(relations, list)
    
    @pytest.mark.asyncio
    async def test_extract_batch_async(self, pipeline):
        """测试异步批量提取"""
        texts = [
            "Alice works at Google.",
            "Bob uses Python.",
            "Charlie is from Microsoft."
        ]
        
        results = await pipeline.extract_batch_async(texts)
        
        assert len(results) == 3
        assert all(isinstance(r, tuple) for r in results)
    
    def test_preprocess_text(self, pipeline):
        """测试文本预处理"""
        # 测试多余空白
        text = "  Alice   works  at   Google.  "
        processed = pipeline._preprocess_text(text)
        assert "  " not in processed
        assert processed.strip() == processed
        
        # 测试特殊字符
        text = "Alice@#$ works at Google!!!"
        processed = pipeline._preprocess_text(text)
        assert "@#$" not in processed
    
    def test_extract_from_documents(self, pipeline):
        """测试从文档提取"""
        documents = [
            {"id": 1, "text": "Alice works at Google."},
            {"id": 2, "text": "Bob uses Python."},
        ]
        
        results = pipeline.extract_from_documents(documents, text_field="text")
        
        assert len(results) == 2
        assert all("entities" in r for r in results)
        assert all("relations" in r for r in results)
        assert all("entity_count" in r for r in results)
        assert all("relation_count" in r for r in results)
        assert all("id" in r for r in results)
    
    def test_extract_from_documents_missing_field(self, pipeline):
        """测试文档缺少文本字段"""
        documents = [
            {"id": 1, "content": "Alice works at Google."},  # 错误的字段名
        ]
        
        results = pipeline.extract_from_documents(documents, text_field="text")
        
        # 应该跳过没有文本字段的文档
        assert len(results) == 0
    
    @pytest.mark.asyncio
    async def test_extract_from_documents_async(self, pipeline):
        """测试异步从文档提取"""
        documents = [
            {"id": 1, "text": "Alice works at Google."},
            {"id": 2, "text": "Bob uses Python."},
        ]
        
        results = await pipeline.extract_from_documents_async(documents, text_field="text")
        
        assert len(results) == 2
        assert all("entities" in r for r in results)
        assert all("relations" in r for r in results)
    
    def test_get_statistics(self, pipeline):
        """测试获取统计信息"""
        text = "Alice works at Google and uses Python."
        entities, relations = pipeline.extract(text)
        
        stats = pipeline.get_statistics(entities, relations)
        
        assert "entity_count" in stats
        assert "relation_count" in stats
        assert "entity_types" in stats
        assert "relation_types" in stats
        assert "avg_entity_confidence" in stats
        assert "avg_relation_confidence" in stats
        assert "unique_entity_types" in stats
        assert "unique_relation_types" in stats
        
        assert stats["entity_count"] == len(entities)
        assert stats["relation_count"] == len(relations)
    
    def test_get_statistics_empty(self, pipeline):
        """测试空结果的统计信息"""
        stats = pipeline.get_statistics([], [])
        
        assert stats["entity_count"] == 0
        assert stats["relation_count"] == 0
        assert stats["avg_entity_confidence"] == 0.0
        assert stats["avg_relation_confidence"] == 0.0
    
    def test_custom_thresholds(self):
        """测试自定义置信度阈值"""
        try:
            pipeline = ExtractionPipeline(
                entity_confidence_threshold=0.7,
                relation_confidence_threshold=0.6
            )
            
            assert pipeline.entity_extractor.confidence_threshold == 0.7
            assert pipeline.relation_extractor.confidence_threshold == 0.6
        except RuntimeError:
            pytest.skip("spaCy model not available")
    
    def test_max_workers(self):
        """测试自定义工作线程数"""
        try:
            pipeline = ExtractionPipeline(max_workers=8)
            assert pipeline.max_workers == 8
        except RuntimeError:
            pytest.skip("spaCy model not available")
