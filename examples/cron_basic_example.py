"""
Cron 定时任务基础示例

演示如何使用 AIOS v2 的 Cron 调度系统。
"""

import asyncio
from pathlib import Path
from datetime import datetime

from aios.scheduler import CronTask, CronManager


async def agent_callback(prompt: str) -> str:
    """
    模拟代理回调函数
    
    Args:
        prompt: 任务提示
        
    Returns:
        代理响应
    """
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 收到任务提示: {prompt}")
    
    # 模拟处理
    await asyncio.sleep(0.5)
    
    response = f"已处理: {prompt}"
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 响应: {response}")
    
    return response


async def notification_callback(task_id: str, result):
    """
    通知回调函数
    
    Args:
        task_id: 任务 ID
        result: 执行结果
    """
    print(f"\n📢 通知: 任务 {task_id} 执行{result.status.value}")
    if result.error:
        print(f"   错误: {result.error}")


async def example_basic():
    """基础示例"""
    print("=" * 60)
    print("基础示例：创建和管理 Cron 任务")
    print("=" * 60)
    
    # 创建工作区
    workspace = Path("data/cron_example")
    workspace.mkdir(parents=True, exist_ok=True)
    
    # 创建任务管理器
    manager = CronManager(
        agent_id="example_agent",
        agent_callback=agent_callback,
        workspace_path=workspace,
        notification_callback=notification_callback
    )
    
    # 创建任务
    task1 = CronTask(
        task_id="daily_summary",
        name="每日摘要",
        schedule="0 8 * * *",  # 每天 8:00
        prompt="请生成今天的日程摘要",
        description="每天早上 8 点生成日程摘要",
        timezone="Asia/Shanghai"
    )
    
    task2 = CronTask(
        task_id="hourly_check",
        name="每小时检查",
        schedule="0 * * * *",  # 每小时
        prompt="检查系统状态",
        description="每小时检查一次系统状态"
    )
    
    # 添加任务
    await manager.add_task(task1)
    await manager.add_task(task2)
    
    print(f"\n✅ 已添加 2 个任务")
    
    # 列出所有任务
    tasks = await manager.list_tasks()
    print(f"\n📋 任务列表:")
    for task in tasks:
        print(f"  - {task.name} ({task.task_id})")
        print(f"    调度: {task.schedule}")
        print(f"    时区: {task.timezone}")
        print(f"    状态: {'启用' if task.enabled else '禁用'}")
    
    # 启动管理器
    await manager.start()
    print(f"\n🚀 任务管理器已启动")
    
    # 运行一段时间
    print(f"\n⏳ 运行 5 秒...")
    await asyncio.sleep(5)
    
    # 停止管理器
    await manager.stop()
    print(f"\n🛑 任务管理器已停止")


async def example_task_management():
    """任务管理示例"""
    print("\n" + "=" * 60)
    print("任务管理示例：更新、禁用、删除任务")
    print("=" * 60)
    
    workspace = Path("data/cron_example")
    
    manager = CronManager(
        agent_id="example_agent",
        agent_callback=agent_callback,
        workspace_path=workspace
    )
    
    await manager.start()
    
    # 创建任务
    task = CronTask(
        task_id="test_task",
        name="测试任务",
        schedule="*/5 * * * *",  # 每 5 分钟
        prompt="执行测试"
    )
    
    await manager.add_task(task)
    print(f"\n✅ 添加任务: {task.name}")
    
    # 更新任务
    task.prompt = "执行更新后的测试"
    task.schedule = "*/10 * * * *"  # 改为每 10 分钟
    await manager.update_task(task)
    print(f"\n✏️  更新任务: 调度改为 {task.schedule}")
    
    # 禁用任务
    await manager.disable_task("test_task")
    print(f"\n⏸️  禁用任务")
    
    # 启用任务
    await manager.enable_task("test_task")
    print(f"\n▶️  启用任务")
    
    # 删除任务
    await manager.delete_task("test_task")
    print(f"\n🗑️  删除任务")
    
    await manager.stop()


async def example_execution_history():
    """执行历史示例"""
    print("\n" + "=" * 60)
    print("执行历史示例：查看任务执行记录")
    print("=" * 60)
    
    workspace = Path("data/cron_example")
    
    manager = CronManager(
        agent_id="example_agent",
        agent_callback=agent_callback,
        workspace_path=workspace
    )
    
    await manager.start()
    
    # 创建一个立即执行的任务（用于演示）
    task = CronTask(
        task_id="immediate_task",
        name="立即执行任务",
        schedule="* * * * *",  # 每分钟
        prompt="立即执行的任务"
    )
    
    await manager.add_task(task)
    
    # 等待任务执行
    print(f"\n⏳ 等待任务执行...")
    await asyncio.sleep(65)  # 等待超过 1 分钟
    
    # 查看执行历史
    history = manager.get_history(task_id="immediate_task")
    print(f"\n📊 执行历史 ({len(history)} 条记录):")
    for result in history:
        print(f"  - 时间: {result.execution_time.strftime('%H:%M:%S')}")
        print(f"    状态: {result.status.value}")
        print(f"    耗时: {result.duration:.2f}s")
        if result.result:
            print(f"    结果: {result.result[:50]}...")
    
    # 查看统计信息
    stats = manager.get_stats(task_id="immediate_task")
    print(f"\n📈 执行统计:")
    print(f"  总执行次数: {stats['total']}")
    print(f"  成功次数: {stats['success']}")
    print(f"  失败次数: {stats['failure']}")
    print(f"  超时次数: {stats['timeout']}")
    print(f"  成功率: {stats['success_rate']:.1%}")
    print(f"  平均耗时: {stats['avg_duration']:.2f}s")
    
    await manager.stop()


async def example_retry_mechanism():
    """重试机制示例"""
    print("\n" + "=" * 60)
    print("重试机制示例：任务失败自动重试")
    print("=" * 60)
    
    call_count = 0
    
    async def failing_callback(prompt: str) -> str:
        """模拟会失败的回调"""
        nonlocal call_count
        call_count += 1
        
        print(f"\n[尝试 {call_count}] 执行任务: {prompt}")
        
        if call_count < 3:
            raise Exception("模拟失败")
        
        return "第 3 次尝试成功"
    
    workspace = Path("data/cron_example")
    
    manager = CronManager(
        agent_id="example_agent",
        agent_callback=failing_callback,
        workspace_path=workspace
    )
    
    await manager.start()
    
    # 创建带重试的任务
    task = CronTask(
        task_id="retry_task",
        name="重试任务",
        schedule="* * * * *",  # 每分钟
        prompt="需要重试的任务",
        max_retries=3,  # 最多重试 3 次
        retry_delay=2,  # 重试延迟 2 秒
        notify_on_success=True,
        notify_on_failure=True
    )
    
    await manager.add_task(task)
    
    # 等待任务执行
    print(f"\n⏳ 等待任务执行（包括重试）...")
    await asyncio.sleep(70)
    
    # 查看执行结果
    history = manager.get_history(task_id="retry_task", limit=1)
    if history:
        result = history[0]
        print(f"\n📊 执行结果:")
        print(f"  状态: {result.status.value}")
        print(f"  重试次数: {result.retry_count}")
        print(f"  总耗时: {result.duration:.2f}s")
        if result.result:
            print(f"  结果: {result.result}")
    
    await manager.stop()


async def example_timezone():
    """时区示例"""
    print("\n" + "=" * 60)
    print("时区示例：不同时区的任务调度")
    print("=" * 60)
    
    workspace = Path("data/cron_example")
    
    manager = CronManager(
        agent_id="example_agent",
        agent_callback=agent_callback,
        workspace_path=workspace
    )
    
    # 创建不同时区的任务
    tasks = [
        CronTask(
            task_id="beijing_task",
            name="北京时间任务",
            schedule="0 9 * * *",  # 每天 9:00
            prompt="北京时间 9:00 的任务",
            timezone="Asia/Shanghai"
        ),
        CronTask(
            task_id="newyork_task",
            name="纽约时间任务",
            schedule="0 9 * * *",  # 每天 9:00
            prompt="纽约时间 9:00 的任务",
            timezone="America/New_York"
        ),
        CronTask(
            task_id="london_task",
            name="伦敦时间任务",
            schedule="0 9 * * *",  # 每天 9:00
            prompt="伦敦时间 9:00 的任务",
            timezone="Europe/London"
        )
    ]
    
    for task in tasks:
        await manager.add_task(task)
    
    await manager.start()
    
    print(f"\n📋 已创建 {len(tasks)} 个不同时区的任务:")
    for task in tasks:
        next_run = manager.scheduler.get_next_run(task.task_id)
        print(f"  - {task.name}")
        print(f"    时区: {task.timezone}")
        print(f"    下次执行: {next_run.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    
    await manager.stop()


async def main():
    """运行所有示例"""
    print("=" * 60)
    print("AIOS v2 Cron 定时任务系统示例")
    print("=" * 60)
    
    # 基础示例
    await example_basic()
    
    # 任务管理示例
    await example_task_management()
    
    # 执行历史示例（需要较长时间）
    # await example_execution_history()
    
    # 重试机制示例（需要较长时间）
    # await example_retry_mechanism()
    
    # 时区示例
    await example_timezone()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成！")
    print("=" * 60)
    print("\n提示: 部分示例需要等待任务执行，已被注释。")
    print("取消注释 example_execution_history() 和 example_retry_mechanism() 查看完整演示。")


if __name__ == "__main__":
    asyncio.run(main())
