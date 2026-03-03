#!/usr/bin/env python
"""
知识图谱可视化演示脚本

创建一个包含多种实体和关系的示例知识图谱，用于演示可视化功能。
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.aios.knowledge_graph import KnowledgeGraphManager
from src.aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType


def create_demo_graph():
    """创建演示知识图谱"""
    
    print("=" * 60)
    print("知识图谱可视化演示")
    print("=" * 60)
    print()
    
    # 创建管理器
    print("📊 创建知识图谱管理器...")
    kg = KnowledgeGraphManager(enable_extraction=False)
    
    # 清空现有数据
    kg.clear()
    print("✅ 已清空现有数据")
    print()
    
    # 创建人物实体
    print("👥 添加人物实体...")
    people = [
        Entity(id="person_1", type=EntityType.PERSON, name="张三", confidence=0.95,
               attributes={"role": "项目经理", "department": "研发部"}),
        Entity(id="person_2", type=EntityType.PERSON, name="李四", confidence=0.92,
               attributes={"role": "开发工程师", "department": "研发部"}),
        Entity(id="person_3", type=EntityType.PERSON, name="王五", confidence=0.90,
               attributes={"role": "测试工程师", "department": "质量部"}),
        Entity(id="person_4", type=EntityType.PERSON, name="赵六", confidence=0.88,
               attributes={"role": "产品经理", "department": "产品部"}),
    ]
    
    for person in people:
        kg.add_entity(person)
        print(f"   ✓ {person.name} ({person.attributes.get('role', 'N/A')})")
    
    print()
    
    # 创建组织实体
    print("🏢 添加组织实体...")
    organizations = [
        Entity(id="org_1", type=EntityType.ORGANIZATION, name="AIOS 团队", confidence=0.98,
               attributes={"type": "研发团队", "size": "20人"}),
        Entity(id="org_2", type=EntityType.ORGANIZATION, name="研发部", confidence=0.95,
               attributes={"type": "部门"}),
        Entity(id="org_3", type=EntityType.ORGANIZATION, name="产品部", confidence=0.93,
               attributes={"type": "部门"}),
    ]
    
    for org in organizations:
        kg.add_entity(org)
        print(f"   ✓ {org.name}")
    
    print()
    
    # 创建项目实体
    print("📁 添加项目实体...")
    projects = [
        Entity(id="project_1", type=EntityType.PROJECT, name="知识图谱系统", confidence=0.96,
               attributes={"status": "进行中", "priority": "高"}),
        Entity(id="project_2", type=EntityType.PROJECT, name="浏览器自动化", confidence=0.94,
               attributes={"status": "已完成", "priority": "高"}),
        Entity(id="project_3", type=EntityType.PROJECT, name="可视化系统", confidence=0.92,
               attributes={"status": "进行中", "priority": "中"}),
    ]
    
    for project in projects:
        kg.add_entity(project)
        print(f"   ✓ {project.name} ({project.attributes.get('status', 'N/A')})")
    
    print()
    
    # 创建技术实体
    print("💻 添加技术实体...")
    technologies = [
        Entity(id="tech_1", type=EntityType.TECHNOLOGY, name="Python", confidence=0.99,
               attributes={"category": "编程语言"}),
        Entity(id="tech_2", type=EntityType.TECHNOLOGY, name="FastAPI", confidence=0.97,
               attributes={"category": "Web框架"}),
        Entity(id="tech_3", type=EntityType.TECHNOLOGY, name="NetworkX", confidence=0.95,
               attributes={"category": "图计算库"}),
        Entity(id="tech_4", type=EntityType.TECHNOLOGY, name="Cytoscape.js", confidence=0.93,
               attributes={"category": "可视化库"}),
    ]
    
    for tech in technologies:
        kg.add_entity(tech)
        print(f"   ✓ {tech.name}")
    
    print()
    
    # 创建概念实体
    print("💡 添加概念实体...")
    concepts = [
        Entity(id="concept_1", type=EntityType.CONCEPT, name="知识图谱", confidence=0.98,
               attributes={"domain": "人工智能"}),
        Entity(id="concept_2", type=EntityType.CONCEPT, name="图数据库", confidence=0.96,
               attributes={"domain": "数据库"}),
        Entity(id="concept_3", type=EntityType.CONCEPT, name="可视化", confidence=0.94,
               attributes={"domain": "数据展示"}),
    ]
    
    for concept in concepts:
        kg.add_entity(concept)
        print(f"   ✓ {concept.name}")
    
    print()
    
    # 创建关系
    print("🔗 添加关系...")
    relations = [
        # 人物与组织的关系
        Relation(id="rel_1", source_id="person_1", target_id="org_1", 
                type=RelationType.WORKS_FOR, confidence=0.95),
        Relation(id="rel_2", source_id="person_2", target_id="org_1", 
                type=RelationType.WORKS_FOR, confidence=0.93),
        Relation(id="rel_3", source_id="person_3", target_id="org_1", 
                type=RelationType.WORKS_FOR, confidence=0.91),
        Relation(id="rel_4", source_id="person_4", target_id="org_1", 
                type=RelationType.WORKS_FOR, confidence=0.89),
        
        # 人物与项目的关系
        Relation(id="rel_5", source_id="person_1", target_id="project_1", 
                type=RelationType.MANAGES, confidence=0.96),
        Relation(id="rel_6", source_id="person_2", target_id="project_1", 
                type=RelationType.CONTRIBUTES_TO, confidence=0.94),
        Relation(id="rel_7", source_id="person_2", target_id="project_2", 
                type=RelationType.CONTRIBUTES_TO, confidence=0.92),
        Relation(id="rel_8", source_id="person_3", target_id="project_1", 
                type=RelationType.CONTRIBUTES_TO, confidence=0.90),
        Relation(id="rel_9", source_id="person_4", target_id="project_3", 
                type=RelationType.MANAGES, confidence=0.88),
        
        # 项目与技术的关系
        Relation(id="rel_10", source_id="project_1", target_id="tech_1", 
                type=RelationType.USES, confidence=0.98),
        Relation(id="rel_11", source_id="project_1", target_id="tech_2", 
                type=RelationType.USES, confidence=0.96),
        Relation(id="rel_12", source_id="project_1", target_id="tech_3", 
                type=RelationType.USES, confidence=0.94),
        Relation(id="rel_13", source_id="project_3", target_id="tech_4", 
                type=RelationType.USES, confidence=0.92),
        
        # 项目与概念的关系
        Relation(id="rel_14", source_id="project_1", target_id="concept_1", 
                type=RelationType.IMPLEMENTS, confidence=0.97),
        Relation(id="rel_15", source_id="project_1", target_id="concept_2", 
                type=RelationType.RELATED_TO, confidence=0.85),
        Relation(id="rel_16", source_id="project_3", target_id="concept_3", 
                type=RelationType.IMPLEMENTS, confidence=0.95),
        
        # 概念之间的关系
        Relation(id="rel_17", source_id="concept_1", target_id="concept_2", 
                type=RelationType.RELATED_TO, confidence=0.88),
        Relation(id="rel_18", source_id="concept_1", target_id="concept_3", 
                type=RelationType.RELATED_TO, confidence=0.86),
        
        # 部门关系
        Relation(id="rel_19", source_id="org_2", target_id="org_1", 
                type=RelationType.PART_OF, confidence=0.99),
        Relation(id="rel_20", source_id="org_3", target_id="org_1", 
                type=RelationType.PART_OF, confidence=0.99),
    ]
    
    for rel in relations:
        kg.add_relation(rel)
    
    print(f"   ✓ 已添加 {len(relations)} 个关系")
    print()
    
    # 保存图谱
    print("💾 保存知识图谱...")
    kg.save()
    print("✅ 保存成功")
    print()
    
    # 显示统计信息
    stats = kg.get_stats()
    print("=" * 60)
    print("📊 知识图谱统计")
    print("=" * 60)
    print(f"实体总数: {stats['entity_count']}")
    print(f"关系总数: {stats['relation_count']}")
    print()
    print("实体类型分布:")
    for entity_type, count in stats.get('entity_types', {}).items():
        print(f"  - {entity_type}: {count}")
    print()
    print("关系类型分布:")
    for relation_type, count in stats.get('relation_types', {}).items():
        print(f"  - {relation_type}: {count}")
    print()
    
    print("=" * 60)
    print("✅ 演示数据创建完成!")
    print("=" * 60)
    print()
    print("下一步:")
    print("1. 启动可视化系统:")
    print("   python start_visualization.py")
    print()
    print("2. 或分别启动服务:")
    print("   # 终端 1: 启动 API 服务器")
    print("   python -m uvicorn src.aios.knowledge_graph.api.app:app --reload")
    print()
    print("   # 终端 2: 启动可视化服务器")
    print("   cd src/aios/knowledge_graph/visualization")
    print("   python server.py")
    print()
    print("3. 在浏览器中访问: http://localhost:8080")
    print()


if __name__ == "__main__":
    create_demo_graph()
