"""Unit tests for InferenceEngine."""

import pytest
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.storage.graph_store import GraphStore
from aios.knowledge_graph.inference.inference_engine import InferenceEngine


class TestInferenceEngine:
    """InferenceEngine 单元测试"""
    
    @pytest.fixture
    def graph_store(self):
        """创建测试用的 GraphStore"""
        store = GraphStore()
        
        # 创建测试数据：A -> B -> C -> D (传递性)
        e1 = Entity(id="e1", type=EntityType.TASK, name="Task A", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.TASK, name="Task B", confidence=0.9)
        e3 = Entity(id="e3", type=EntityType.TASK, name="Task C", confidence=0.9)
        e4 = Entity(id="e4", type=EntityType.TASK, name="Task D", confidence=0.9)
        
        store.add_entity(e1)
        store.add_entity(e2)
        store.add_entity(e3)
        store.add_entity(e4)
        
        # A depends_on B, B depends_on C, C depends_on D
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.DEPENDS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e2", target_id="e3", type=RelationType.DEPENDS_ON, confidence=0.9)
        r3 = Relation(id="r3", source_id="e3", target_id="e4", type=RelationType.DEPENDS_ON, confidence=0.9)
        
        store.add_relation(r1)
        store.add_relation(r2)
        store.add_relation(r3)
        
        return store
    
    @pytest.fixture
    def inference_engine(self, graph_store):
        """创建测试用的 InferenceEngine"""
        return InferenceEngine(graph_store, confidence_threshold=0.5)
    
    def test_infer_transitive_relations(self, inference_engine):
        """测试传递性推理"""
        inferred = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON, max_depth=3)
        
        # 应该推理出：A -> C, A -> D, B -> D
        assert len(inferred) >= 3
        
        # 验证推理出的关系
        inferred_keys = {(r.source_id, r.target_id) for r in inferred}
        assert ("e1", "e3") in inferred_keys  # A -> C
        assert ("e1", "e4") in inferred_keys  # A -> D
        assert ("e2", "e4") in inferred_keys  # B -> D
        
        # 验证是推理关系
        for rel in inferred:
            assert rel.is_inferred
            assert rel.attributes.get("inference_type") == "transitive"
    
    def test_infer_transitive_confidence_decay(self, inference_engine):
        """测试传递性推理的置信度衰减"""
        inferred = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON, max_depth=3)
        
        # 找到不同深度的推理关系
        depth_1 = [r for r in inferred if r.attributes.get("depth") == 1]
        depth_2 = [r for r in inferred if r.attributes.get("depth") == 2]
        
        if depth_1 and depth_2:
            # 深度越大，置信度应该越低
            avg_conf_1 = sum(r.confidence for r in depth_1) / len(depth_1)
            avg_conf_2 = sum(r.confidence for r in depth_2) / len(depth_2)
            assert avg_conf_2 < avg_conf_1
    
    def test_infer_symmetric_relations(self):
        """测试对称性推理"""
        store = GraphStore()
        
        # 创建对称关系测试数据
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.PERSON, name="Bob", confidence=0.9)
        
        store.add_entity(e1)
        store.add_entity(e2)
        
        # Alice related_to Bob
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.RELATED_TO, confidence=0.9)
        store.add_relation(r1)
        
        engine = InferenceEngine(store, confidence_threshold=0.5)
        inferred = engine.infer_symmetric_relations()
        
        # 应该推理出：Bob related_to Alice
        assert len(inferred) == 1
        assert inferred[0].source_id == "e2"
        assert inferred[0].target_id == "e1"
        assert inferred[0].type == RelationType.RELATED_TO
        assert inferred[0].is_inferred
        assert inferred[0].attributes.get("inference_type") == "symmetric"
    
    def test_infer_hierarchical_relations(self, inference_engine):
        """测试层次推理"""
        inferred = inference_engine.infer_hierarchical_relations()
        
        # 层次推理应该包含传递性推理（DEPENDS_ON 是传递性但不是层次性）
        # 由于测试数据使用 DEPENDS_ON，层次推理可能为空
        assert isinstance(inferred, list)
        
        # 验证所有推理关系都是推理出来的
        for rel in inferred:
            assert rel.is_inferred
    
    def test_infer_all(self, inference_engine):
        """测试执行所有推理"""
        all_inferred = inference_engine.infer_all()
        
        # 应该包含传递性和对称性推理
        assert len(all_inferred) >= 3
        
        # 验证去重
        keys = [(r.source_id, r.target_id, r.type.value) for r in all_inferred]
        assert len(keys) == len(set(keys))
    
    def test_apply_inferences(self, inference_engine, graph_store):
        """测试应用推理结果"""
        original_count = len(graph_store.relation_index)
        
        inferred = inference_engine.apply_inferences(add_to_graph=True)
        
        # 图谱中的关系数量应该增加
        new_count = len(graph_store.relation_index)
        assert new_count > original_count
        assert new_count == original_count + len(inferred)
    
    def test_apply_inferences_no_add(self, inference_engine, graph_store):
        """测试不添加推理结果到图谱"""
        original_count = len(graph_store.relation_index)
        
        inferred = inference_engine.apply_inferences(add_to_graph=False)
        
        # 图谱中的关系数量不应该变化
        new_count = len(graph_store.relation_index)
        assert new_count == original_count
        assert len(inferred) > 0
    
    def test_confidence_threshold(self):
        """测试置信度阈值过滤"""
        store = GraphStore()
        
        e1 = Entity(id="e1", type=EntityType.TASK, name="Task A", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.TASK, name="Task B", confidence=0.9)
        e3 = Entity(id="e3", type=EntityType.TASK, name="Task C", confidence=0.9)
        
        store.add_entity(e1)
        store.add_entity(e2)
        store.add_entity(e3)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.DEPENDS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e2", target_id="e3", type=RelationType.DEPENDS_ON, confidence=0.9)
        
        store.add_relation(r1)
        store.add_relation(r2)
        
        # 使用高阈值
        engine = InferenceEngine(store, confidence_threshold=0.9)
        inferred = engine.infer_transitive_relations(RelationType.DEPENDS_ON, max_depth=2)
        
        # 所有推理关系的置信度应该高于阈值
        for rel in inferred:
            assert rel.confidence >= 0.9
    
    def test_cache(self, inference_engine):
        """测试推理缓存"""
        # 第一次推理
        inferred1 = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON)
        
        # 第二次推理（应该使用缓存）
        inferred2 = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON)
        
        # 结果应该相同
        assert len(inferred1) == len(inferred2)
        
        # 清空缓存
        inference_engine.clear_cache()
        
        # 再次推理
        inferred3 = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON)
        assert len(inferred3) == len(inferred1)
    
    def test_get_inference_stats(self, inference_engine):
        """测试获取推理统计"""
        stats = inference_engine.get_inference_stats()
        
        assert "total_inferred" in stats
        assert "inference_types" in stats
        assert "avg_confidence" in stats
        assert "cache_size" in stats
        
        assert stats["total_inferred"] >= 3
        assert "transitive" in stats["inference_types"]
    
    def test_non_transitive_relation(self, inference_engine):
        """测试非传递性关系不进行传递推理"""
        # WORKS_ON 不是传递性关系
        inferred = inference_engine.infer_transitive_relations(RelationType.WORKS_ON)
        
        assert len(inferred) == 0
    
    def test_max_depth_limit(self):
        """测试最大深度限制"""
        store = GraphStore()
        
        # 创建长链：A -> B -> C -> D -> E
        for i in range(5):
            e = Entity(id=f"e{i}", type=EntityType.TASK, name=f"Task {i}", confidence=0.9)
            store.add_entity(e)
        
        for i in range(4):
            r = Relation(
                id=f"r{i}",
                source_id=f"e{i}",
                target_id=f"e{i+1}",
                type=RelationType.DEPENDS_ON,
                confidence=0.9
            )
            store.add_relation(r)
        
        engine = InferenceEngine(store, confidence_threshold=0.5)
        
        # 限制深度为 2
        inferred = engine.infer_transitive_relations(RelationType.DEPENDS_ON, max_depth=2)
        
        # 验证没有超过深度限制的推理
        for rel in inferred:
            depth = rel.attributes.get("depth", 0)
            assert depth <= 2
