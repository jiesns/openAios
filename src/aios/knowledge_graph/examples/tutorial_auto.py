"""自动运行的学习教程 - 展示知识图谱系统的核心功能"""

from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.inference.inference_engine import InferenceEngine
import time


def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def pause(seconds=1):
    """暂停"""
    time.sleep(seconds)


def main():
    """主教程流程"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║          知识图谱系统 - 学习教程（自动运行）                    ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")
    
    # 第 1 课：创建管理器
    print_section("第 1 课：创建知识图谱管理器")
    print("\n创建管理器...")
    pause()
    
    manager = KnowledgeGraphManager(
        persist_path="data/tutorial_auto.db",
        auto_save=True,
        enable_extraction=True
    )
    print("✅ 管理器创建成功！")
    
    # 第 2 课：添加实体
    print_section("第 2 课：添加实体")
    print("\n添加实体到图谱...")
    pause()
    
    alice = Entity(
        id=Entity.generate_id(),
        type=EntityType.PERSON,
        name="Alice",
        attributes={"role": "Developer", "level": "Senior"},
        confidence=0.95
    )
    manager.add_entity(alice)
    print(f"✅ 添加实体: {alice.name} (Person)")
    
    google = Entity(
        id=Entity.generate_id(),
        type=EntityType.ORGANIZATION,
        name="Google",
        confidence=0.98
    )
    manager.add_entity(google)
    print(f"✅ 添加实体: {google.name} (Organization)")
    
    python = Entity(
        id=Entity.generate_id(),
        type=EntityType.TECHNOLOGY,
        name="Python",
        attributes={"version": "3.13"},
        confidence=1.0
    )
    manager.add_entity(python)
    print(f"✅ 添加实体: {python.name} (Technology)")
    
    # 第 3 课：添加关系
    print_section("第 3 课：添加关系")
    print("\n建立实体之间的关系...")
    pause()
    
    relation1 = Relation(
        id=Relation.generate_id(),
        source_id=alice.id,
        target_id=google.id,
        type=RelationType.WORKS_ON,
        confidence=0.9,
        is_inferred=False
    )
    manager.add_relation(relation1)
    print(f"✅ {alice.name} WORKS_ON {google.name}")
    
    relation2 = Relation(
        id=Relation.generate_id(),
        source_id=alice.id,
        target_id=python.id,
        type=RelationType.USES,
        confidence=0.95,
        is_inferred=False
    )
    manager.add_relation(relation2)
    print(f"✅ {alice.name} USES {python.name}")
    
    # 第 4 课：查询图谱
    print_section("第 4 课：查询图谱")
    print("\n查询图谱统计信息...")
    pause()
    
    stats = manager.get_stats()
    print(f"\n📊 图谱统计:")
    print(f"   实体总数: {stats['entity_count']}")
    print(f"   关系总数: {stats['relation_count']}")
    print(f"   实体类型: {stats.get('entity_types', {})}")
    
    print("\n查询人物实体...")
    pause()
    persons = manager.get_entities_by_type(EntityType.PERSON)
    print(f"👥 找到 {len(persons)} 个人物:")
    for person in persons:
        print(f"   - {person.name}")
    
    print(f"\n查询 {alice.name} 的邻居...")
    pause()
    neighbors = manager.get_neighbors(alice.id)
    print(f"🔗 {alice.name} 的邻居 ({len(neighbors)} 个):")
    for neighbor in neighbors:
        print(f"   - {neighbor.name} ({neighbor.type.value})")
    
    # 第 5 课：提取知识
    print_section("第 5 课：从文本提取知识")
    
    text = "Bob works at Microsoft and uses JavaScript for development."
    print(f"\n文本: \"{text}\"")
    print("\n提取知识...")
    pause()
    
    if manager.enable_extraction:
        entities, relations = manager.extract_from_text(text)
        
        print(f"\n✅ 提取结果:")
        print(f"   实体数: {len(entities)}")
        for entity in entities:
            print(f"   - {entity.name} ({entity.type.value})")
        
        if relations:
            print(f"   关系数: {len(relations)}")
    else:
        print("⚠️  知识提取功能未启用")
    
    # 第 6 课：推理
    print_section("第 6 课：知识推理")
    print("\n运行推理引擎...")
    pause()
    
    inference_engine = InferenceEngine(
        manager.graph_store,
        confidence_threshold=0.5
    )
    
    inferred = inference_engine.infer_all()
    print(f"\n🧠 推理出 {len(inferred)} 个新关系")
    
    if inferred:
        print("\n示例推理关系:")
        for rel in inferred[:3]:
            source = manager.get_entity(rel.source_id)
            target = manager.get_entity(rel.target_id)
            if source and target:
                print(f"   - {source.name} {rel.type.value} {target.name}")
                print(f"     (置信度: {rel.confidence:.2f})")
    
    applied = inference_engine.apply_inferences(add_to_graph=True)
    print(f"\n✅ 已将 {len(applied)} 个推理关系添加到图谱")
    
    # 第 7 课：导出
    print_section("第 7 课：导出图谱")
    print("\n导出图谱到 JSON 文件...")
    pause()
    
    export_path = "data/tutorial_auto_export.json"
    manager.export_to_file(export_path)
    print(f"✅ 图谱已导出到: {export_path}")
    
    # 最终统计
    final_stats = manager.get_stats()
    print(f"\n📊 最终统计:")
    print(f"   实体: {final_stats['entity_count']}")
    print(f"   关系: {final_stats['relation_count']}")
    
    # 完成
    print_section("🎉 教程完成！")
    
    print("""
你已经学会了知识图谱系统的核心功能：

✅ 创建知识图谱管理器
✅ 添加实体和关系
✅ 查询图谱
✅ 从文本提取知识
✅ 使用推理引擎
✅ 导出图谱

下一步学习：
1. 查看 LEARNING_GUIDE.md 了解详细说明
2. 运行 interactive_tutorial.py 进行交互式学习
3. 查看其他示例代码
4. 尝试构建自己的知识图谱！

文档位置:
- LEARNING_GUIDE.md - 详细学习指南
- QUICKSTART.md - 快速开始
- README.md - 完整文档

示例代码:
- examples/basic_usage.py - 基本使用
- examples/api_example.py - REST API
- examples/sdk_example.py - Python SDK
- examples/aios_integration_example.py - AIOS 集成
""")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
