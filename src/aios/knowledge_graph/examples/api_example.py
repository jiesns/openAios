"""REST API 使用示例"""

import requests
import time

# API 基础 URL
BASE_URL = "http://localhost:8000"

# API 密钥（可选，开发模式下不需要）
API_KEY = None  # 或者设置为你的 API 密钥

# 设置请求头
headers = {}
if API_KEY:
    headers["X-API-Key"] = API_KEY


def check_health():
    """检查 API 健康状态"""
    print("=== 检查 API 健康状态 ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态: {response.status_code}")
    print(f"响应: {response.json()}\n")


def create_entities():
    """创建实体"""
    print("=== 创建实体 ===")
    
    # 创建人物实体
    person_data = {
        "type": "Person",
        "name": "Alice",
        "attributes": {
            "role": "AI Researcher",
            "team": "Knowledge Graph"
        },
        "confidence": 0.95
    }
    
    response = requests.post(
        f"{BASE_URL}/entities",
        json=person_data,
        headers=headers
    )
    person = response.json()
    print(f"创建人物: {person['name']} (ID: {person['id']})")
    
    # 创建项目实体
    project_data = {
        "type": "Project",
        "name": "AIOS Knowledge Graph",
        "attributes": {
            "status": "active",
            "priority": "high"
        },
        "confidence": 0.98
    }
    
    response = requests.post(
        f"{BASE_URL}/entities",
        json=project_data,
        headers=headers
    )
    project = response.json()
    print(f"创建项目: {project['name']} (ID: {project['id']})")
    
    # 创建技术实体
    tech_data = {
        "type": "Technology",
        "name": "Python",
        "attributes": {
            "version": "3.13",
            "category": "programming language"
        },
        "confidence": 1.0
    }
    
    response = requests.post(
        f"{BASE_URL}/entities",
        json=tech_data,
        headers=headers
    )
    tech = response.json()
    print(f"创建技术: {tech['name']} (ID: {tech['id']})\n")
    
    return person, project, tech


def create_relations(person, project, tech):
    """创建关系"""
    print("=== 创建关系 ===")
    
    # Alice 在 AIOS Knowledge Graph 项目上工作
    relation1_data = {
        "subject_id": person["id"],
        "relation_type": "WORKS_ON",
        "object_id": project["id"],
        "confidence": 0.9
    }
    
    response = requests.post(
        f"{BASE_URL}/relations",
        json=relation1_data,
        headers=headers
    )
    relation1 = response.json()
    print(f"创建关系: {person['name']} WORKS_ON {project['name']}")
    
    # Alice 使用 Python
    relation2_data = {
        "subject_id": person["id"],
        "relation_type": "USES",
        "object_id": tech["id"],
        "confidence": 0.95
    }
    
    response = requests.post(
        f"{BASE_URL}/relations",
        json=relation2_data,
        headers=headers
    )
    relation2 = response.json()
    print(f"创建关系: {person['name']} USES {tech['name']}")
    
    # 项目使用 Python
    relation3_data = {
        "subject_id": project["id"],
        "relation_type": "USES",
        "object_id": tech["id"],
        "confidence": 1.0
    }
    
    response = requests.post(
        f"{BASE_URL}/relations",
        json=relation3_data,
        headers=headers
    )
    relation3 = response.json()
    print(f"创建关系: {project['name']} USES {tech['name']}\n")


def list_entities():
    """列出实体"""
    print("=== 列出所有实体 ===")
    
    response = requests.get(f"{BASE_URL}/entities")
    entities = response.json()
    
    print(f"总共 {len(entities)} 个实体:")
    for entity in entities:
        print(f"  - {entity['name']} ({entity['type']})")
    print()


def get_neighbors(entity_id, entity_name):
    """获取邻居节点"""
    print(f"=== 获取 {entity_name} 的邻居节点 ===")
    
    response = requests.get(f"{BASE_URL}/entities/{entity_id}/neighbors")
    neighbors = response.json()
    
    print(f"找到 {len(neighbors)} 个邻居:")
    for neighbor in neighbors:
        print(f"  - {neighbor['name']} ({neighbor['type']})")
    print()


def get_statistics():
    """获取统计信息"""
    print("=== 获取图谱统计信息 ===")
    
    response = requests.get(f"{BASE_URL}/stats")
    stats = response.json()
    
    print(f"实体总数: {stats['entity_count']}")
    print(f"关系总数: {stats['relation_count']}")
    print(f"实体类型分布: {stats['entity_type_distribution']}")
    print(f"关系类型分布: {stats['relation_type_distribution']}\n")


def get_visualization():
    """获取可视化数据"""
    print("=== 获取可视化数据 ===")
    
    response = requests.get(f"{BASE_URL}/visualization/graph?max_nodes=10")
    viz_data = response.json()
    
    print(f"节点数: {len(viz_data['nodes'])}")
    print(f"边数: {len(viz_data['edges'])}")
    print("\n节点:")
    for node in viz_data['nodes'][:5]:  # 只显示前 5 个
        print(f"  - {node['data']['label']} ({node['data']['type']})")
    print()


def main():
    """主函数"""
    print("=" * 60)
    print("知识图谱 REST API 使用示例")
    print("=" * 60)
    print()
    
    # 检查 API 健康状态
    try:
        check_health()
    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到 API 服务器")
        print("请先启动服务器: python -m aios.knowledge_graph.api.server")
        return
    
    # 创建实体
    person, project, tech = create_entities()
    
    # 创建关系
    create_relations(person, project, tech)
    
    # 列出实体
    list_entities()
    
    # 获取邻居节点
    get_neighbors(person["id"], person["name"])
    
    # 获取统计信息
    get_statistics()
    
    # 获取可视化数据
    get_visualization()
    
    print("=" * 60)
    print("示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
