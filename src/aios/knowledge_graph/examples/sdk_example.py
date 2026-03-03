"""Python SDK 使用示例"""

from aios.knowledge_graph.sdk.client import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType


def basic_usage():
    """基本使用示例"""
    print("=" * 60)
    print("Python SDK 基本使用示例")
    print("=" * 60)
    print()
    
    # 创建客户端（使用上下文管理器自动清理资源）
    with KnowledgeGraphClient(base_url="http://localhost:8000") as client:
        
        # 1. 检查健康状态
        print("=== 1. 检查 API 健康状态 ===")
        health = client.health_check()
        print(f"状态: {health['status']}\n")
        
        # 2. 创建实体
        print("=== 2. 创建实体 ===")
        
        # 创建人物
        alice = client.create_entity(
            entity_type=EntityType.PERSON,
            name="Alice",
            attributes={"role": "Developer", "level": "Senior"},
            confidence=0.95
        )
        print(f"创建人物: {alice['name']} (ID: {alice['id']})")
        
        # 创建项目
        project = client.create_entity(
            entity_type=EntityType.PROJECT,
            name="Knowledge Graph System",
            attributes={"status": "active"},
            confidence=0.98
        )
        print(f"创建项目: {project['name']} (ID: {project['id']})")
        
        # 创建技术
        python = client.create_entity(
            entity_type=EntityType.TECHNOLOGY,
            name="Python",
            attributes={"version": "3.13"},
            confidence=1.0
        )
        print(f"创建技术: {python['name']} (ID: {python['id']})\n")
        
        # 3. 创建关系
        print("=== 3. 创建关系 ===")
        
        # Alice 在项目上工作
        rel1 = client.create_relation(
            subject_id=alice["id"],
            relation_type=RelationType.WORKS_ON,
            object_id=project["id"],
            confidence=0.9
        )
        print(f"创建关系: {alice['name']} WORKS_ON {project['name']}")
        
        # Alice 使用 Python
        rel2 = client.create_relation(
            subject_id=alice["id"],
            relation_type=RelationType.USES,
            object_id=python["id"],
            confidence=0.95
        )
        print(f"创建关系: {alice['name']} USES {python['name']}\n")
        
        # 4. 查询实体
        print("=== 4. 查询实体 ===")
        
        # 获取单个实体
        retrieved_alice = client.get_entity(alice["id"])
        print(f"获取实体: {retrieved_alice['name']}")
        
        # 列出所有人物
        persons = client.list_entities(entity_type=EntityType.PERSON, limit=10)
        print(f"人物列表: {len(persons)} 个")
        for person in persons:
            print(f"  - {person['name']}")
        print()
        
        # 5. 查询关系
        print("=== 5. 查询关系 ===")
        
        # 列出所有 WORKS_ON 关系
        work_relations = client.list_relations(
            relation_type=RelationType.WORKS_ON,
            limit=10
        )
        print(f"WORKS_ON 关系: {len(work_relations)} 个")
        for rel in work_relations:
            print(f"  - {rel['subject_id']} -> {rel['object_id']}")
        print()
        
        # 6. 获取邻居节点
        print("=== 6. 获取邻居节点 ===")
        
        neighbors = client.get_neighbors(alice["id"])
        print(f"{alice['name']} 的邻居: {len(neighbors)} 个")
        for neighbor in neighbors:
            print(f"  - {neighbor['name']} ({neighbor['type']})")
        print()
        
        # 7. 获取统计信息
        print("=== 7. 获取统计信息 ===")
        
        stats = client.get_stats()
        print(f"实体总数: {stats['entity_count']}")
        print(f"关系总数: {stats['relation_count']}")
        print(f"实体类型分布: {stats['entity_type_distribution']}")
        print(f"关系类型分布: {stats['relation_type_distribution']}\n")
        
        # 8. 获取可视化数据
        print("=== 8. 获取可视化数据 ===")
        
        viz_data = client.get_visualization_data(max_nodes=10)
        print(f"可视化节点数: {len(viz_data['nodes'])}")
        print(f"可视化边数: {len(viz_data['edges'])}\n")
        
        print("=" * 60)
        print("示例完成！")
        print("=" * 60)


def batch_operations():
    """批量操作示例"""
    print("\n" + "=" * 60)
    print("批量操作示例")
    print("=" * 60)
    print()
    
    with KnowledgeGraphClient() as client:
        
        print("=== 批量创建实体 ===")
        
        # 创建多个团队成员
        team_members = []
        for i, name in enumerate(["Bob", "Charlie", "Diana"], 1):
            member = client.create_entity(
                entity_type=EntityType.PERSON,
                name=name,
                attributes={"role": "Developer", "team_id": i},
                confidence=0.9
            )
            team_members.append(member)
            print(f"创建成员: {member['name']}")
        
        print(f"\n总共创建了 {len(team_members)} 个团队成员\n")
        
        # 创建项目
        project = client.create_entity(
            entity_type=EntityType.PROJECT,
            name="Team Project",
            confidence=0.95
        )
        
        print("=== 批量创建关系 ===")
        
        # 为每个成员创建 WORKS_ON 关系
        for member in team_members:
            client.create_relation(
                subject_id=member["id"],
                relation_type=RelationType.WORKS_ON,
                object_id=project["id"],
                confidence=0.85
            )
            print(f"{member['name']} WORKS_ON {project['name']}")
        
        print("\n批量操作完成！\n")


def error_handling():
    """错误处理示例"""
    print("=" * 60)
    print("错误处理示例")
    print("=" * 60)
    print()
    
    with KnowledgeGraphClient() as client:
        
        print("=== 1. 处理不存在的实体 ===")
        try:
            entity = client.get_entity("nonexistent_id")
            print(f"获取到实体: {entity}")
        except Exception as e:
            print(f"捕获错误: {type(e).__name__}: {e}\n")
        
        print("=== 2. 处理无效的关系 ===")
        try:
            # 尝试创建关系，但源实体不存在
            client.create_relation(
                subject_id="invalid_id",
                relation_type=RelationType.WORKS_ON,
                object_id="another_invalid_id",
                confidence=0.5
            )
        except Exception as e:
            print(f"捕获错误: {type(e).__name__}: {e}\n")
        
        print("错误处理示例完成！\n")


def main():
    """主函数"""
    try:
        # 基本使用
        basic_usage()
        
        # 批量操作
        batch_operations()
        
        # 错误处理
        error_handling()
        
    except Exception as e:
        print(f"\n错误: {e}")
        print("\n请确保 API 服务器正在运行:")
        print("  python -m aios.knowledge_graph.api.server")


if __name__ == "__main__":
    main()
