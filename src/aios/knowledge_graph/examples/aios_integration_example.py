"""AIOS 集成使用示例"""

from aios.knowledge_graph.integration.aios_adapter import AIOSKnowledgeGraphAdapter
from aios.knowledge_graph.core.models import EntityType


def session_tracking_example():
    """会话追踪示例"""
    print("=" * 60)
    print("会话追踪示例")
    print("=" * 60)
    print()
    
    # 创建适配器
    adapter = AIOSKnowledgeGraphAdapter(
        auto_extract=True,
        enable_recommendations=True
    )
    
    # 初始化
    adapter.initialize_on_startup()
    
    print("=== 1. 追踪会话消息 ===")
    
    # 模拟用户对话
    conversations = [
        {
            "session_id": "session_001",
            "user": "I'm working on the AIOS project with Python",
            "assistant": "Great! AIOS is an AI operating system. Python is a great choice for development."
        },
        {
            "session_id": "session_001",
            "user": "I need to implement a knowledge graph",
            "assistant": "The knowledge graph system uses NetworkX and spaCy for entity extraction."
        },
        {
            "session_id": "session_002",
            "user": "Alice is the lead developer",
            "assistant": "Alice is leading the development team on this project."
        }
    ]
    
    for conv in conversations:
        adapter.on_session_message(
            session_id=conv["session_id"],
            user_message=conv["user"],
            assistant_response=conv["assistant"]
        )
        print(f"追踪会话 {conv['session_id']}")
    
    print(f"\n已追踪 {len(conversations)} 个对话\n")
    
    # 获取统计信息
    stats = adapter.kg_manager.get_stats()
    print(f"提取的实体数: {stats['entity_count']}")
    print(f"提取的关系数: {stats['relation_count']}\n")


def skill_tracking_example():
    """技能追踪示例"""
    print("=" * 60)
    print("技能追踪示例")
    print("=" * 60)
    print()
    
    adapter = AIOSKnowledgeGraphAdapter()
    adapter.initialize_on_startup()
    
    print("=== 1. 追踪技能使用 ===")
    
    # 模拟技能使用
    skills = [
        {
            "name": "Code Generator",
            "description": "Generates code based on requirements",
            "user_id": "user_001",
            "success": True
        },
        {
            "name": "Code Analyzer",
            "description": "Analyzes code quality and suggests improvements",
            "user_id": "user_001",
            "success": True
        },
        {
            "name": "Code Generator",
            "description": "Generates code based on requirements",
            "user_id": "user_002",
            "success": True
        },
        {
            "name": "Bug Finder",
            "description": "Finds potential bugs in code",
            "user_id": "user_001",
            "success": False
        }
    ]
    
    for skill in skills:
        adapter.on_skill_used(
            skill_name=skill["name"],
            skill_description=skill["description"],
            user_id=skill["user_id"],
            success=skill["success"]
        )
        status = "成功" if skill["success"] else "失败"
        print(f"追踪技能: {skill['name']} - {status}")
    
    print(f"\n已追踪 {len(skills)} 次技能使用\n")
    
    # 查看技能统计
    print("=== 2. 查看技能统计 ===")
    
    # 获取 Code Generator 技能
    skill_entity = adapter.kg_manager.get_entity("skill_code_generator")
    if skill_entity:
        print(f"技能: {skill_entity.name}")
        print(f"使用次数: {skill_entity.attributes.get('usage_count', 0)}")
        print(f"成功次数: {skill_entity.attributes.get('success_count', 0)}")
        success_rate = (skill_entity.attributes.get('success_count', 0) / 
                       skill_entity.attributes.get('usage_count', 1)) * 100
        print(f"成功率: {success_rate:.1f}%\n")


def task_tracking_example():
    """任务追踪示例"""
    print("=" * 60)
    print("任务追踪示例")
    print("=" * 60)
    print()
    
    adapter = AIOSKnowledgeGraphAdapter()
    adapter.initialize_on_startup()
    
    print("=== 1. 追踪任务完成 ===")
    
    # 模拟任务完成
    tasks = [
        {
            "name": "Implement REST API",
            "description": "Create FastAPI endpoints for knowledge graph",
            "project": "Knowledge Graph System",
            "user_id": "user_001"
        },
        {
            "name": "Write Tests",
            "description": "Write unit tests for API endpoints",
            "project": "Knowledge Graph System",
            "user_id": "user_001"
        },
        {
            "name": "Update Documentation",
            "description": "Update API documentation",
            "project": "Knowledge Graph System",
            "user_id": "user_002"
        }
    ]
    
    for task in tasks:
        adapter.on_task_completed(
            task_name=task["name"],
            task_description=task["description"],
            project_name=task["project"],
            user_id=task["user_id"]
        )
        print(f"追踪任务: {task['name']}")
    
    print(f"\n已追踪 {len(tasks)} 个任务\n")
    
    # 查看项目结构
    print("=== 2. 查看项目结构 ===")
    
    project_entity = adapter.kg_manager.get_entity("project_knowledge_graph_system")
    if project_entity:
        # 获取项目的所有任务
        tasks = adapter.kg_manager.get_neighbors(
            project_entity.id,
            direction="in"
        )
        print(f"项目: {project_entity.name}")
        print(f"任务数: {len(tasks)}")
        for task in tasks:
            if task.type == EntityType.TASK:
                print(f"  - {task.name}")
        print()


def context_enhancement_example():
    """上下文增强示例"""
    print("=" * 60)
    print("上下文增强示例")
    print("=" * 60)
    print()
    
    adapter = AIOSKnowledgeGraphAdapter()
    adapter.initialize_on_startup()
    
    # 先添加一些知识
    print("=== 1. 添加知识 ===")
    
    adapter.on_session_message(
        session_id="session_001",
        user_message="I'm using Python and FastAPI for the API",
        assistant_response="Great choices! FastAPI is a modern web framework."
    )
    
    adapter.on_task_completed(
        task_name="API Development",
        task_description="Develop REST API",
        project_name="Knowledge Graph"
    )
    
    print("已添加知识到图谱\n")
    
    # 获取查询的上下文
    print("=== 2. 获取查询上下文 ===")
    
    queries = [
        "How do I use the API?",
        "What technologies are we using?",
        "Tell me about the project"
    ]
    
    for query in queries:
        context = adapter.get_context_for_query(query, max_entities=5)
        print(f"查询: {query}")
        print(f"  提取的实体: {len(context['query_entities'])}")
        print(f"  相关实体: {len(context['related_entities'])}")
        
        if context['query_entities']:
            print("  实体:")
            for entity in context['query_entities'][:3]:
                print(f"    - {entity['name']} ({entity['type']})")
        print()


def recommendation_example():
    """推荐功能示例"""
    print("=" * 60)
    print("推荐功能示例")
    print("=" * 60)
    print()
    
    adapter = AIOSKnowledgeGraphAdapter(enable_recommendations=True)
    adapter.initialize_on_startup()
    
    # 添加一些技能使用记录
    print("=== 1. 添加技能使用记录 ===")
    
    skills_data = [
        ("Code Generator", "user_001"),
        ("Code Analyzer", "user_001"),
        ("Bug Finder", "user_002"),
        ("Test Generator", "user_002"),
        ("Documentation Writer", "user_003")
    ]
    
    for skill_name, user_id in skills_data:
        adapter.on_skill_used(
            skill_name=skill_name,
            skill_description=f"{skill_name} skill",
            user_id=user_id,
            success=True
        )
    
    print(f"已添加 {len(skills_data)} 条技能使用记录\n")
    
    # 推荐技能
    print("=== 2. 推荐技能 ===")
    
    for user_id in ["user_001", "user_004"]:
        recommendations = adapter.recommend_skills(user_id, top_k=3)
        print(f"为 {user_id} 推荐的技能:")
        if recommendations:
            for skill in recommendations:
                print(f"  - {skill['name']}")
                print(f"    使用次数: {skill['attributes'].get('usage_count', 0)}")
        else:
            print("  暂无推荐")
        print()
    
    # 推荐相关实体
    print("=== 3. 推荐相关实体 ===")
    
    # 获取一个实体
    entities = adapter.kg_manager.get_entities_by_type(EntityType.TECHNOLOGY)
    if entities:
        entity = entities[0]
        related = adapter.recommend_related_entities(entity.id, top_k=3)
        print(f"与 {entity.name} 相关的实体:")
        for rel_entity in related:
            print(f"  - {rel_entity['name']} ({rel_entity['type']})")
    print()


def complete_workflow_example():
    """完整工作流示例"""
    print("=" * 60)
    print("完整 AIOS 集成工作流")
    print("=" * 60)
    print()
    
    # 创建适配器
    adapter = AIOSKnowledgeGraphAdapter(
        auto_extract=True,
        enable_recommendations=True
    )
    
    # 初始化
    adapter.initialize_on_startup()
    
    print("=== 模拟 AIOS 工作流 ===\n")
    
    # 1. 用户开始会话
    print("1. 用户开始会话")
    adapter.on_session_message(
        session_id="session_123",
        user_message="I want to build a REST API for the knowledge graph",
        assistant_response="I can help you with that. We'll use FastAPI and Python."
    )
    
    # 2. 用户使用技能
    print("2. 用户使用 Code Generator 技能")
    adapter.on_skill_used(
        skill_name="Code Generator",
        skill_description="Generates API code",
        user_id="user_alice",
        success=True
    )
    
    # 3. 任务完成
    print("3. 任务完成")
    adapter.on_task_completed(
        task_name="Create API Endpoints",
        task_description="Implement REST API endpoints",
        project_name="Knowledge Graph API",
        user_id="user_alice"
    )
    
    # 4. 获取上下文增强
    print("4. 获取上下文增强")
    context = adapter.get_context_for_query(
        "How do I test the API?",
        max_entities=5
    )
    print(f"   找到 {len(context['related_entities'])} 个相关实体")
    
    # 5. 获取推荐
    print("5. 获取技能推荐")
    recommendations = adapter.recommend_skills("user_alice", top_k=3)
    print(f"   推荐了 {len(recommendations)} 个技能")
    
    # 6. 查看统计
    print("6. 查看图谱统计")
    stats = adapter.kg_manager.get_stats()
    print(f"   实体: {stats['entity_count']}, 关系: {stats['relation_count']}")
    
    # 7. 关闭
    print("7. 保存并关闭")
    adapter.shutdown()
    
    print("\n工作流完成！\n")


def main():
    """主函数"""
    try:
        # 会话追踪
        session_tracking_example()
        
        # 技能追踪
        skill_tracking_example()
        
        # 任务追踪
        task_tracking_example()
        
        # 上下文增强
        context_enhancement_example()
        
        # 推荐功能
        recommendation_example()
        
        # 完整工作流
        complete_workflow_example()
        
        print("=" * 60)
        print("所有示例完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
