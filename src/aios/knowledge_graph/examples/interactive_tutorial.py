"""交互式学习教程 - 逐步学习知识图谱系统"""

from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.query.query_engine import QueryEngine
from aios.knowledge_graph.inference.inference_engine import InferenceEngine


def print_section(title):
    """打印章节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def wait_for_enter(message="按 Enter 继续..."):
    """等待用户按 Enter"""
    input(f"\n{message}")


def lesson_1_create_manager():
    """第 1 课：创建知识图谱管理器"""
    print_section("第 1 课：创建知识图谱管理器")
    
    print("""
知识图谱管理器是系统的核心接口，负责：
- 管理实体和关系
- 知识提取
- 持久化存储
- 查询和推理

让我们创建第一个管理器：
""")
    
    print("代码:")
    print("""
manager = KnowledgeGraphManager(
    persist_path="data/tutorial.db",  # 存储路径
    auto_save=True,                    # 自动保存
    enable_extraction=True             # 启用知识提取
)
""")
    
    wait_for_enter()
    
    manager = KnowledgeGraphManager(
        persist_path="data/tutorial.db",
        auto_save=True,
        enable_extraction=True
    )
    
    print("✅ 管理器创建成功！")
    return manager


def lesson_2_add_entities(manager):
    """第 2 课：添加实体"""
    print_section("第 2 课：添加实体")
    
    print("""
实体是知识图谱的节点，代表现实世界的对象。
每个实体有：
- ID: 唯一标识符
- Type: 类型（Person, Organization, Technology 等）
- Name: 名称
- Confidence: 置信度 (0.0-1.0)
- Attributes: 自定义属性

让我们添加几个实体：
""")
    
    print("代码:")
    print("""
# 创建人物实体
alice = Entity(
    id=Entity.generate_id(),
    type=EntityType.PERSON,
    name="Alice",
    attributes={"role": "Developer", "level": "Senior"},
    confidence=0.95
)
manager.add_entity(alice)
""")
    
    wait_for_enter()
    
    # 创建实体
    alice = Entity(
        id=Entity.generate_id(),
        type=EntityType.PERSON,
        name="Alice",
        attributes={"role": "Developer", "level": "Senior"},
        confidence=0.95
    )
    manager.add_entity(alice)
    print(f"✅ 添加实体: {alice.name} (ID: {alice.id})")
    
    google = Entity(
        id=Entity.generate_id(),
        type=EntityType.ORGANIZATION,
        name="Google",
        confidence=0.98
    )
    manager.add_entity(google)
    print(f"✅ 添加实体: {google.name} (ID: {google.id})")
    
    python = Entity(
        id=Entity.generate_id(),
        type=EntityType.TECHNOLOGY,
        name="Python",
        attributes={"version": "3.13"},
        confidence=1.0
    )
    manager.add_entity(python)
    print(f"✅ 添加实体: {python.name} (ID: {python.id})")
    
    return alice, google, python


def lesson_3_add_relations(manager, alice, google, python):
    """第 3 课：添加关系"""
    print_section("第 3 课：添加关系")
    
    print("""
关系是知识图谱的边，连接两个实体。
每个关系有：
- Source ID: 源实体 ID
- Target ID: 目标实体 ID
- Type: 关系类型（WORKS_ON, USES 等）
- Confidence: 置信度

让我们建立实体之间的关系：
""")
    
    print("代码:")
    print("""
# Alice 在 Google 工作
relation1 = Relation(
    id=Relation.generate_id(),
    source_id=alice.id,
    target_id=google.id,
    type=RelationType.WORKS_ON,
    confidence=0.9
)
manager.add_relation(relation1)
""")
    
    wait_for_enter()
    
    # 创建关系
    relation1 = Relation(
        id=Relation.generate_id(),
        source_id=alice.id,
        target_id=google.id,
        type=RelationType.WORKS_ON,
        confidence=0.9,
        is_inferred=False
    )
    manager.add_relation(relation1)
    print(f"✅ 添加关系: {alice.name} WORKS_ON {google.name}")
    
    relation2 = Relation(
        id=Relation.generate_id(),
        source_id=alice.id,
        target_id=python.id,
        type=RelationType.USES,
        confidence=0.95,
        is_inferred=False
    )
    manager.add_relation(relation2)
    print(f"✅ 添加关系: {alice.name} USES {python.name}")


def lesson_4_query_graph(manager, alice):
    """第 4 课：查询图谱"""
    print_section("第 4 课：查询图谱")
    
    print("""
现在我们可以查询图谱了！
常用查询：
- 获取统计信息
- 按类型查询实体
- 获取邻居节点
- 查找路径
""")
    
    wait_for_enter("按 Enter 查看统计信息...")
    
    # 统计信息
    stats = manager.get_stats()
    print(f"\n📊 图谱统计:")
    print(f"   实体总数: {stats['entity_count']}")
    print(f"   关系总数: {stats['relation_count']}")
    print(f"   实体类型: {stats.get('entity_types', {})}")
    print(f"   关系类型: {stats.get('relation_types', {})}")
    
    wait_for_enter("按 Enter 查询人物实体...")
    
    # 按类型查询
    persons = manager.get_entities_by_type(EntityType.PERSON)
    print(f"\n👥 人物实体 ({len(persons)} 个):")
    for person in persons:
        print(f"   - {person.name}")
    
    wait_for_enter("按 Enter 查询邻居节点...")
    
    # 查询邻居
    neighbors = manager.get_neighbors(alice.id)
    print(f"\n🔗 {alice.name} 的邻居 ({len(neighbors)} 个):")
    for neighbor in neighbors:
        print(f"   - {neighbor.name} ({neighbor.type.value})")


def lesson_5_extract_knowledge(manager):
    """第 5 课：从文本提取知识"""
    print_section("第 5 课：从文本提取知识")
    
    print("""
知识图谱系统可以自动从文本中提取实体和关系！
这使用了 spaCy 的 NLP 能力。

让我们从一段文本中提取知识：
""")
    
    text = "Bob works at Microsoft and uses JavaScript for web development."
    print(f"文本: \"{text}\"")
    
    wait_for_enter("按 Enter 开始提取...")
    
    if manager.enable_extraction:
        entities, relations = manager.extract_from_text(text)
        
        print(f"\n✅ 提取结果:")
        print(f"   实体数: {len(entities)}")
        for entity in entities:
            print(f"   - {entity.name} ({entity.type.value}, 置信度: {entity.confidence:.2f})")
        
        print(f"\n   关系数: {len(relations)}")
        for relation in relations:
            source = manager.get_entity(relation.source_id)
            target = manager.get_entity(relation.target_id)
            if source and target:
                print(f"   - {source.name} {relation.type.value} {target.name}")
    else:
        print("⚠️  知识提取功能未启用（需要安装 spaCy）")


def lesson_6_inference(manager):
    """第 6 课：知识推理"""
    print_section("第 6 课：知识推理")
    
    print("""
推理引擎可以从现有知识推导出新的关系！

推理类型：
1. 传递性推理: A→B, B→C ⇒ A→C
2. 对称性推理: A↔B ⇒ B↔A
3. 层次推理: 基于 BELONGS_TO 和 CONTAINS

让我们运行推理引擎：
""")
    
    wait_for_enter("按 Enter 开始推理...")
    
    inference_engine = InferenceEngine(
        manager.graph_store,
        confidence_threshold=0.5,
        max_depth=3
    )
    
    # 执行推理
    inferred = inference_engine.infer_all()
    
    print(f"\n🧠 推理结果:")
    print(f"   推理出 {len(inferred)} 个新关系")
    
    if inferred:
        print(f"\n   示例推理关系:")
        for rel in inferred[:3]:
            source = manager.get_entity(rel.source_id)
            target = manager.get_entity(rel.target_id)
            if source and target:
                print(f"   - {source.name} {rel.type.value} {target.name}")
                print(f"     (置信度: {rel.confidence:.2f}, 推理得出)")
    
    # 应用推理
    wait_for_enter("按 Enter 将推理结果添加到图谱...")
    
    applied = inference_engine.apply_inferences(add_to_graph=True)
    print(f"\n✅ 已将 {len(applied)} 个推理关系添加到图谱")


def lesson_7_export(manager):
    """第 7 课：导出图谱"""
    print_section("第 7 课：导出图谱")
    
    print("""
你可以将图谱导出为 JSON 文件，方便：
- 备份数据
- 分享知识
- 迁移到其他系统

让我们导出图谱：
""")
    
    wait_for_enter("按 Enter 导出...")
    
    export_path = "data/tutorial_export.json"
    manager.export_to_file(export_path)
    
    print(f"\n✅ 图谱已导出到: {export_path}")
    
    # 显示最终统计
    stats = manager.get_stats()
    print(f"\n📊 最终统计:")
    print(f"   实体: {stats['entity_count']}")
    print(f"   关系: {stats['relation_count']}")


def main():
    """主教程流程"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║          知识图谱系统 - 交互式学习教程                          ║
║                                                                  ║
║  本教程将带你逐步学习知识图谱系统的核心功能                    ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")
    
    wait_for_enter("按 Enter 开始学习...")
    
    try:
        # 第 1 课：创建管理器
        manager = lesson_1_create_manager()
        
        # 第 2 课：添加实体
        alice, google, python = lesson_2_add_entities(manager)
        
        # 第 3 课：添加关系
        lesson_3_add_relations(manager, alice, google, python)
        
        # 第 4 课：查询图谱
        lesson_4_query_graph(manager, alice)
        
        # 第 5 课：提取知识
        lesson_5_extract_knowledge(manager)
        
        # 第 6 课：推理
        lesson_6_inference(manager)
        
        # 第 7 课：导出
        lesson_7_export(manager)
        
        # 完成
        print_section("🎉 恭喜！教程完成！")
        
        print("""
你已经学会了：
✅ 创建知识图谱管理器
✅ 添加实体和关系
✅ 查询图谱
✅ 从文本提取知识
✅ 使用推理引擎
✅ 导出图谱

下一步：
1. 查看 LEARNING_GUIDE.md 了解更多细节
2. 运行其他示例代码
3. 尝试构建自己的知识图谱！

示例代码位置:
- examples/basic_usage.py
- examples/api_example.py
- examples/sdk_example.py
- examples/aios_integration_example.py
""")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
