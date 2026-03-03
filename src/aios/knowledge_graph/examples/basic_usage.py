"""Basic usage example for AIOS Knowledge Graph System."""

from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType, GraphQuery, QueryType
from aios.knowledge_graph.query.query_engine import QueryEngine
from aios.knowledge_graph.inference.inference_engine import InferenceEngine


def main():
    """演示知识图谱系统的基本用法"""
    
    print("=" * 60)
    print("AIOS Knowledge Graph System - Basic Usage Example")
    print("=" * 60)
    
    # 1. 创建知识图谱管理器
    print("\n1. 创建知识图谱管理器...")
    manager = KnowledgeGraphManager(
        persist_path="data/knowledge_graph.db",
        auto_save=True,
        enable_extraction=True
    )
    
    # 2. 从文本中提取知识
    print("\n2. 从文本中提取知识...")
    text = """
    Alice works at Google and uses Python for development.
    Bob is from Microsoft and also uses Python.
    Google and Microsoft are technology companies.
    """
    
    if manager.enable_extraction:
        entities, relations = manager.extract_from_text(text)
        print(f"   提取到 {len(entities)} 个实体和 {len(relations)} 个关系")
        
        for entity in entities[:3]:
            print(f"   - 实体: {entity.name} ({entity.type.value})")
    else:
        print("   知识提取功能未启用（需要安装 spaCy）")
        
        # 手动添加一些示例数据
        print("   手动添加示例数据...")
        e1 = Entity(id="e1", type=EntityType.PERSON, name="Alice", confidence=0.9)
        e2 = Entity(id="e2", type=EntityType.ORGANIZATION, name="Google", confidence=0.95)
        e3 = Entity(id="e3", type=EntityType.TECHNOLOGY, name="Python", confidence=1.0)
        
        manager.add_entity(e1)
        manager.add_entity(e2)
        manager.add_entity(e3)
        
        r1 = Relation(id="r1", source_id="e1", target_id="e2", type=RelationType.WORKS_ON, confidence=0.9)
        r2 = Relation(id="r2", source_id="e1", target_id="e3", type=RelationType.USES, confidence=0.9)
        
        manager.add_relation(r1)
        manager.add_relation(r2)
    
    # 3. 查询图谱
    print("\n3. 查询图谱...")
    stats = manager.get_stats()
    print(f"   图谱统计: {stats['entity_count']} 个实体, {stats['relation_count']} 个关系")
    
    # 查询特定类型的实体
    persons = manager.get_entities_by_type(EntityType.PERSON)
    print(f"   找到 {len(persons)} 个人物实体")
    
    # 4. 使用查询引擎
    print("\n4. 使用查询引擎进行高级查询...")
    query_engine = QueryEngine(manager.graph_store)
    
    # 查询所有实体
    query = GraphQuery(query_type=QueryType.ENTITY, limit=10)
    result = query_engine.execute(query)
    print(f"   查询结果: {len(result.entities)} 个实体")
    
    # 按名称查找实体
    if result.entities:
        first_entity = result.entities[0]
        similar = query_engine.find_entities_by_name(first_entity.name[:3])
        print(f"   按名称查找: 找到 {len(similar)} 个相似实体")
    
    # 5. 使用推理引擎
    print("\n5. 使用推理引擎进行知识推理...")
    inference_engine = InferenceEngine(manager.graph_store, confidence_threshold=0.5)
    
    # 执行所有推理
    inferred = inference_engine.infer_all()
    print(f"   推理出 {len(inferred)} 个新关系")
    
    if inferred:
        print(f"   示例推理关系:")
        for rel in inferred[:3]:
            source = manager.get_entity(rel.source_id)
            target = manager.get_entity(rel.target_id)
            if source and target:
                print(f"   - {source.name} -> {rel.type.value} -> {target.name} (置信度: {rel.confidence:.2f})")
    
    # 应用推理结果
    applied = inference_engine.apply_inferences(add_to_graph=True)
    print(f"   已将 {len(applied)} 个推理关系添加到图谱")
    
    # 6. 获取推理统计
    print("\n6. 推理统计信息...")
    inf_stats = inference_engine.get_inference_stats()
    print(f"   总推理数: {inf_stats['total_inferred']}")
    print(f"   平均置信度: {inf_stats['avg_confidence']:.2f}")
    print(f"   推理类型: {inf_stats['inference_types']}")
    
    # 7. 导出图谱
    print("\n7. 导出图谱...")
    manager.export_to_file("data/knowledge_graph_export.json")
    print("   图谱已导出到 data/knowledge_graph_export.json")
    
    # 8. 最终统计
    print("\n8. 最终图谱统计...")
    final_stats = manager.get_stats()
    print(f"   实体总数: {final_stats['entity_count']}")
    print(f"   关系总数: {final_stats['relation_count']}")
    print(f"   实体类型分布: {final_stats.get('entity_types', {})}")
    print(f"   关系类型分布: {final_stats.get('relation_types', {})}")
    
    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
