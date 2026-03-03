"""
AIOS v2 模块使用示例

展示如何使用记忆、技能、工具和任务模块。
"""

import asyncio
import logging
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 导入模块
from aios.memory import MemorySystem, MemoryType
from aios.skills import SkillSystem
from aios.tools import ToolPolicySystem, ToolPolicy, PermissionLevel, OperationType, ExecutionContext
from aios.tasks import TaskSystem, TaskPriority


async def memory_example():
    """记忆系统示例"""
    print("\n=== 记忆系统示例 ===")
    
    # 创建记忆系统
    memory = MemorySystem(
        agent_id="agent_001",
        similarity_threshold=0.7
    )
    
    # 添加短期记忆
    await memory.add_memory(
        "用户询问了关于 Python 异步编程的问题",
        memory_type=MemoryType.SHORT_TERM,
        importance=0.8
    )
    
    await memory.add_memory(
        "用户想要学习 asyncio 库的使用",
        memory_type=MemoryType.SHORT_TERM,
        importance=0.7
    )
    
    # 搜索记忆
    results = await memory.search("Python 异步", top_k=5, use_hybrid=False)
    print(f"搜索结果: {len(results)} 条")
    for result in results:
        print(f"  - {result.memory.content} (分数: {result.score:.2f})")
    
    # 获取统计信息
    stats = memory.get_stats()
    print(f"记忆统计: {stats}")


async def skill_example():
    """技能系统示例"""
    print("\n=== 技能系统示例 ===")
    
    # 创建技能系统
    skills = SkillSystem(
        agent_id="agent_001",
        workspace_path="./examples",
        hot_reload=False
    )
    
    await skills.initialize()
    
    # 列出技能
    skill_list = await skills.list_skills()
    print(f"已加载技能: {len(skill_list)} 个")
    for skill in skill_list:
        print(f"  - {skill.name}: {skill.metadata.description}")
    
    # 执行技能（如果有示例技能）
    if skill_list:
        skill = skill_list[0]
        try:
            result = await skills.execute_skill(
                skill.id,
                text="Hello AIOS",
                operation="upper"
            )
            print(f"技能执行结果: {result}")
        except Exception as e:
            print(f"技能执行失败: {e}")
    
    # 获取统计信息
    stats = skills.get_stats()
    print(f"技能统计: {stats}")
    
    await skills.cleanup()


async def tool_policy_example():
    """工具策略示例"""
    print("\n=== 工具策略系统示例 ===")
    
    # 创建工具策略系统
    policy_system = ToolPolicySystem(
        default_permission=PermissionLevel.SAFE_WRITE,
        enable_sandbox=True
    )
    
    # 注册工具策略
    policy = ToolPolicy(
        tool_name="file_reader",
        permission_level=PermissionLevel.READ_ONLY,
        allowed_operations={OperationType.FILE_READ},
        sandbox_enabled=False
    )
    policy_system.register_policy(policy)
    
    # 定义工具处理函数
    async def read_file(path: str) -> str:
        """读取文件"""
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    # 创建执行上下文
    context = ExecutionContext(
        tool_name="file_reader",
        operation=OperationType.FILE_READ,
        parameters={"path": "examples/example_skill.py"},
        agent_id="agent_001"
    )
    
    # 执行工具
    result = await policy_system.execute_tool(context, read_file)
    
    if result.success:
        print(f"工具执行成功，耗时: {result.execution_time:.2f}s")
        print(f"沙箱使用: {result.sandbox_used}")
    else:
        print(f"工具执行失败: {result.error}")
    
    # 获取统计信息
    stats = policy_system.get_stats()
    print(f"工具策略统计: {stats}")


async def task_example():
    """任务系统示例"""
    print("\n=== 任务系统示例 ===")
    
    # 创建任务系统
    task_system = TaskSystem(
        max_concurrent=5,
        enable_retry=True
    )
    
    await task_system.start()
    
    # 定义任务处理函数
    async def process_data(data: str, delay: float = 0.5) -> str:
        """处理数据"""
        await asyncio.sleep(delay)
        return f"处理完成: {data}"
    
    # 创建任务
    task1 = await task_system.create_task(
        name="任务1",
        handler=process_data,
        parameters={"data": "数据A", "delay": 0.3},
        priority=TaskPriority.HIGH
    )
    
    task2 = await task_system.create_task(
        name="任务2",
        handler=process_data,
        parameters={"data": "数据B", "delay": 0.2},
        priority=TaskPriority.NORMAL,
        dependencies={task1.id}  # 依赖任务1
    )
    
    task3 = await task_system.create_task(
        name="任务3",
        handler=process_data,
        parameters={"data": "数据C", "delay": 0.1},
        priority=TaskPriority.URGENT
    )
    
    print(f"创建了 3 个任务")
    
    # 等待任务完成
    await task_system.wait_for_task(task1.id)
    print(f"任务1完成: {task1.result}")
    
    await task_system.wait_for_task(task2.id)
    print(f"任务2完成: {task2.result}")
    
    await task_system.wait_for_task(task3.id)
    print(f"任务3完成: {task3.result}")
    
    # 获取统计信息
    stats = task_system.get_stats()
    print(f"任务统计: {stats}")
    
    await task_system.stop()


async def main():
    """主函数"""
    print("AIOS v2 模块使用示例\n")
    
    # 运行各个示例
    await memory_example()
    await skill_example()
    await tool_policy_example()
    await task_example()
    
    print("\n示例运行完成！")


if __name__ == "__main__":
    asyncio.run(main())
