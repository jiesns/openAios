"""
Cron 定时任务系统 - 高级示例

演示高级功能：重试机制、时区支持、通知回调等。
"""

import asyncio
import logging
from pathlib import Path
from datetime import datetime
import random

from aios.cron import CronManager, TaskStatus

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class TaskSimulator:
    """任务模拟器"""
    
    def __init__(self, failure_rate: float = 0.3):
        """
        初始化模拟器
        
        Args:
            failure_rate: 失败率（0-1）
        """
        self.failure_rate = failure_rate
        self.execution_count = 0
    
    async def process(self, prompt: str) -> str:
        """
        模拟任务处理
        
        Args:
            prompt: 任务提示
            
        Returns:
            处理结果
            
        Raises:
            Exception: 模拟失败
        """
        self.execution_count += 1
        logger.info(f"[Execution #{self.execution_count}] Processing: {prompt}")
        
        # 模拟处理时间
        processing_time = random.uniform(0.5, 2.0)
        await asyncio.sleep(processing_time)
        
        # 模拟随机失败
        if random.random() < self.failure_rate:
            raise Exception("Simulated failure")
        
        result = f"Success at {datetime.now().strftime('%H:%M:%S')}: {prompt}"
        return result


async def main():
    """主函数"""
    
    # 创建工作空间
    workspace = Path("./workspace/cron_advanced")
    workspace.mkdir(parents=True, exist_ok=True)
    
    # 创建任务模拟器
    simulator = TaskSimulator(failure_rate=0.3)  # 30% 失败率
    
    # 通知统计
    notification_stats = {
        'success': 0,
        'failure': 0,
        'timeout': 0
    }
    
    async def notification_callback(task_id: str, result):
        """通知回调"""
        notification_stats[result.status.value] += 1
        
        if result.status == TaskStatus.SUCCESS:
            logger.info(f"📧 Notification: Task {task_id} succeeded")
            logger.info(f"   Duration: {result.duration:.2f}s")
            logger.info(f"   Retries: {result.retry_count}")
        elif result.status == TaskStatus.FAILURE:
            logger.error(f"📧 Notification: Task {task_id} failed")
            logger.error(f"   Error: {result.error}")
            logger.error(f"   Retries: {result.retry_count}")
        elif result.status == TaskStatus.TIMEOUT:
            logger.warning(f"📧 Notification: Task {task_id} timed out")
            logger.warning(f"   Retries: {result.retry_count}")
    
    # 创建管理器
    manager = CronManager(
        agent_id="advanced_agent",
        agent_callback=simulator.process,
        workspace_path=workspace,
        notification_callback=notification_callback
    )
    
    try:
        # 初始化
        logger.info("=== Initializing CronManager ===")
        await manager.initialize()
        
        # 任务 1：高重试次数
        logger.info("\n=== Adding Task 1: High Retry Count ===")
        task1 = await manager.add_task(
            schedule="* * * * *",  # 每分钟
            prompt="高重试任务",
            name="高重试任务",
            description="失败时会重试多次",
            timezone="Asia/Shanghai",
            max_retries=5,  # 最多重试 5 次
            retry_delay=10,  # 重试间隔 10 秒
            timeout=30,
            notify_on_success=True,
            notify_on_failure=True
        )
        
        # 任务 2：短超时时间
        logger.info("\n=== Adding Task 2: Short Timeout ===")
        task2 = await manager.add_task(
            schedule="*/2 * * * *",  # 每 2 分钟
            prompt="短超时任务",
            name="短超时任务",
            description="超时时间很短，容易超时",
            timezone="Asia/Shanghai",
            max_retries=2,
            retry_delay=5,
            timeout=1,  # 1 秒超时
            notify_on_success=False,
            notify_on_failure=True
        )
        
        # 任务 3：不同时区
        logger.info("\n=== Adding Task 3: Different Timezone ===")
        task3 = await manager.add_task(
            schedule="*/3 * * * *",  # 每 3 分钟
            prompt="纽约时区任务",
            name="纽约时区任务",
            description="使用纽约时区",
            timezone="America/New_York",  # 纽约时区
            max_retries=1,
            timeout=30,
            notify_on_success=True,
            notify_on_failure=True
        )
        
        # 显示任务信息
        logger.info("\n=== Task Information ===")
        tasks = await manager.list_tasks()
        for task in tasks:
            next_run = await manager.get_next_run(task.task_id)
            logger.info(f"\nTask: {task.name}")
            logger.info(f"  Schedule: {task.schedule}")
            logger.info(f"  Timezone: {task.timezone}")
            logger.info(f"  Next run: {next_run}")
            logger.info(f"  Max retries: {task.max_retries}")
            logger.info(f"  Retry delay: {task.retry_delay}s")
            logger.info(f"  Timeout: {task.timeout}s")
        
        # 运行 10 分钟
        logger.info("\n=== Running for 10 minutes ===")
        logger.info("Monitoring task executions...")
        logger.info("Press Ctrl+C to stop\n")
        
        # 定期显示统计信息
        for i in range(10):
            await asyncio.sleep(60)  # 每分钟
            
            logger.info(f"\n--- Minute {i+1} Statistics ---")
            logger.info(f"Total executions: {simulator.execution_count}")
            logger.info(f"Notifications: Success={notification_stats['success']}, "
                       f"Failure={notification_stats['failure']}, "
                       f"Timeout={notification_stats['timeout']}")
            
            # 显示每个任务的统计
            for task in tasks:
                stats = await manager.get_task_stats(task.task_id)
                if stats['total_executions'] > 0:
                    logger.info(f"\n{task.name}:")
                    logger.info(f"  Executions: {stats['total_executions']}")
                    logger.info(f"  Success rate: {stats['success_rate']:.2%}")
                    logger.info(f"  Avg duration: {stats['avg_duration']:.2f}s")
        
        # 最终报告
        logger.info("\n=== Final Report ===")
        
        # 总体统计
        logger.info("\nOverall Statistics:")
        logger.info(f"  Total executions: {simulator.execution_count}")
        logger.info(f"  Success notifications: {notification_stats['success']}")
        logger.info(f"  Failure notifications: {notification_stats['failure']}")
        logger.info(f"  Timeout notifications: {notification_stats['timeout']}")
        
        # 每个任务的详细统计
        logger.info("\nPer-Task Statistics:")
        for task in tasks:
            stats = await manager.get_task_stats(task.task_id)
            logger.info(f"\n{task.name}:")
            logger.info(f"  Total executions: {stats['total_executions']}")
            logger.info(f"  Success count: {stats['success_count']}")
            logger.info(f"  Failure count: {stats['failure_count']}")
            logger.info(f"  Timeout count: {stats['timeout_count']}")
            logger.info(f"  Success rate: {stats['success_rate']:.2%}")
            logger.info(f"  Average duration: {stats['avg_duration']:.2f}s")
            
            # 显示最近的执行记录
            history = await manager.get_task_history(task.task_id, limit=5)
            if history:
                logger.info(f"  Recent executions:")
                for result in history:
                    status_icon = {
                        TaskStatus.SUCCESS: "✅",
                        TaskStatus.FAILURE: "❌",
                        TaskStatus.TIMEOUT: "⏱️"
                    }.get(result.status, "❓")
                    logger.info(f"    {status_icon} {result.execution_time.strftime('%H:%M:%S')} - "
                              f"{result.status.value} (retries: {result.retry_count}, "
                              f"duration: {result.duration:.2f}s)")
        
    except KeyboardInterrupt:
        logger.info("\n\nStopped by user")
    
    finally:
        # 关闭管理器
        logger.info("\nShutting down...")
        await manager.shutdown()
        logger.info("Done!")


if __name__ == "__main__":
    asyncio.run(main())
