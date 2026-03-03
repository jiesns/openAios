#!/usr/bin/env python3
"""
AIOS v2 性能基准测试

测试系统各组件的性能。
"""

import sys
import time
import asyncio
from pathlib import Path


sys.path.insert(0, "src")


async def benchmark_event_loop():
    """测试事件循环性能"""
    from aios.core import EventLoop
    
    print("\n📊 测试事件循环...")
    
    loop = EventLoop()
    await loop.start()
    
    # 测试事件发布
    event_count = 1000
    start = time.time()
    
    for i in range(event_count):
        await loop.publish("test_event", {"index": i})
    
    end = time.time()
    duration = end - start
    
    await loop.stop()
    
    print(f"  事件数量: {event_count}")
    print(f"  总耗时: {duration:.3f}s")
    print(f"  平均耗时: {duration/event_count*1000:.3f}ms")
    print(f"  吞吐量: {event_count/duration:.0f} events/s")


async def benchmark_memory_search():
    """测试记忆搜索性能"""
    from aios.memory import MemorySystem
    
    print("\n📊 测试记忆搜索...")
    
    memory = MemorySystem(agent_id="benchmark")
    await memory.initialize()
    
    # 添加测试数据
    doc_count = 100
    print(f"  添加 {doc_count} 个文档...")
    
    for i in range(doc_count):
        await memory.add_memory(
            content=f"这是测试文档 {i}，包含一些测试内容。",
            memory_type="short_term",
            metadata={"index": i}
        )
    
    # 测试搜索
    search_count = 100
    start = time.time()
    
    for i in range(search_count):
        results = await memory.search("测试", limit=5)
    
    end = time.time()
    duration = end - start
    
    print(f"  搜索次数: {search_count}")
    print(f"  总耗时: {duration:.3f}s")
    print(f"  平均耗时: {duration/search_count*1000:.3f}ms")
    print(f"  吞吐量: {search_count/duration:.0f} searches/s")


async def benchmark_skill_execution():
    """测试技能执行性能"""
    from aios.skills import SkillSystem
    
    print("\n📊 测试技能执行...")
    
    skills = SkillSystem(
        agent_id="benchmark",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    # 测试 bash 技能
    exec_count = 50
    start = time.time()
    
    for i in range(exec_count):
        await skills.execute_skill(
            skill_id="benchmark_bash",
            command="echo test"
        )
    
    end = time.time()
    duration = end - start
    
    print(f"  执行次数: {exec_count}")
    print(f"  总耗时: {duration:.3f}s")
    print(f"  平均耗时: {duration/exec_count*1000:.3f}ms")
    print(f"  吞吐量: {exec_count/duration:.0f} executions/s")


async def main():
    """主函数"""
    print("⚡ AIOS v2 性能基准测试")
    print("="*60)
    
    benchmarks = [
        ("事件循环", benchmark_event_loop),
        ("记忆搜索", benchmark_memory_search),
        ("技能执行", benchmark_skill_execution)
    ]
    
    for name, benchmark_func in benchmarks:
        try:
            await benchmark_func()
        except Exception as e:
            print(f"\n❌ {name} 测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ 基准测试完成")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
