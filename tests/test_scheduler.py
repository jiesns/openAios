"""
Cron 调度系统测试
"""

import pytest
import asyncio
import tempfile
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aios.scheduler import (
    CronTask,
    TaskExecutionResult,
    TaskStatus,
    CronScheduler,
    TaskExecutor,
    TaskHistory,
    CronManager
)


class TestCronTask:
    """测试 CronTask 数据模型"""
    
    def test_init(self):
        """测试初始化"""
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示"
        )
        
        assert task.task_id == "test_task"
        assert task.schedule == "0 8 * * *"
        assert task.prompt == "测试提示"
        assert task.enabled is True
        assert task.timezone == "UTC"
        assert task.created_at is not None
    
    def test_to_dict(self):
        """测试转换为字典"""
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示",
            name="测试任务"
        )
        
        data = task.to_dict()
        assert data['task_id'] == "test_task"
        assert data['schedule'] == "0 8 * * *"
        assert data['name'] == "测试任务"
    
    def test_from_dict(self):
        """测试从字典创建"""
        data = {
            'task_id': "test_task",
            'schedule': "0 8 * * *",
            'prompt': "测试提示",
            'name': "测试任务",
            'enabled': True,
            'timezone': "UTC",
            'max_retries': 2,
            'retry_delay': 60,
            'timeout': 300,
            'notify_on_success': False,
            'notify_on_failure': True
        }
        
        task = CronTask.from_dict(data)
        assert task.task_id == "test_task"
        assert task.name == "测试任务"
        assert task.max_retries == 2


class TestTaskExecutionResult:
    """测试 TaskExecutionResult 数据模型"""
    
    def test_init(self):
        """测试初始化"""
        result = TaskExecutionResult(
            task_id="test_task",
            execution_time=datetime.now(),
            status=TaskStatus.SUCCESS,
            result="执行成功"
        )
        
        assert result.task_id == "test_task"
        assert result.status == TaskStatus.SUCCESS
        assert result.result == "执行成功"
    
    def test_to_dict(self):
        """测试转换为字典"""
        result = TaskExecutionResult(
            task_id="test_task",
            execution_time=datetime.now(),
            status=TaskStatus.SUCCESS
        )
        
        data = result.to_dict()
        assert data['task_id'] == "test_task"
        assert data['status'] == "success"


class TestCronScheduler:
    """测试 CronScheduler"""
    
    def test_init(self):
        """测试初始化"""
        scheduler = CronScheduler()
        assert scheduler._running is False
        assert len(scheduler._tasks) == 0
    
    def test_add_task(self):
        """测试添加任务"""
        scheduler = CronScheduler()
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示"
        )
        
        scheduler.add_task(task)
        assert "test_task" in scheduler._tasks
        assert "test_task" in scheduler._next_run
    
    def test_add_invalid_cron(self):
        """测试添加无效的 Cron 表达式"""
        scheduler = CronScheduler()
        
        task = CronTask(
            task_id="test_task",
            schedule="invalid cron",
            prompt="测试提示"
        )
        
        with pytest.raises(ValueError, match="无效的 Cron 表达式"):
            scheduler.add_task(task)
    
    def test_add_invalid_timezone(self):
        """测试添加无效的时区"""
        scheduler = CronScheduler()
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示",
            timezone="Invalid/Timezone"
        )
        
        with pytest.raises(ValueError, match="无效的时区"):
            scheduler.add_task(task)
    
    def test_remove_task(self):
        """测试移除任务"""
        scheduler = CronScheduler()
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示"
        )
        
        scheduler.add_task(task)
        scheduler.remove_task("test_task")
        
        assert "test_task" not in scheduler._tasks
        assert "test_task" not in scheduler._next_run
    
    def test_calculate_next_run(self):
        """测试计算下次执行时间"""
        scheduler = CronScheduler()
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",  # 每天 8:00
            prompt="测试提示",
            timezone="UTC"
        )
        
        # 使用固定时间测试
        base_time = datetime(2026, 3, 1, 7, 0, 0, tzinfo=ZoneInfo("UTC"))
        next_run = scheduler.calculate_next_run(task, base_time)
        
        # 下次执行应该是今天 8:00
        assert next_run.hour == 8
        assert next_run.minute == 0
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """测试启动和停止"""
        scheduler = CronScheduler()
        
        await scheduler.start()
        assert scheduler._running is True
        
        await scheduler.stop()
        assert scheduler._running is False


class TestTaskExecutor:
    """测试 TaskExecutor"""
    
    @pytest.mark.asyncio
    async def test_execute_success(self):
        """测试成功执行"""
        async def agent_callback(prompt: str) -> str:
            return f"响应: {prompt}"
        
        executor = TaskExecutor(agent_callback)
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示"
        )
        
        result = await executor.execute(task)
        
        assert result.status == TaskStatus.SUCCESS
        assert result.result == "响应: 测试提示"
        assert result.retry_count == 0
    
    @pytest.mark.asyncio
    async def test_execute_timeout(self):
        """测试执行超时"""
        async def agent_callback(prompt: str) -> str:
            await asyncio.sleep(2)
            return "响应"
        
        executor = TaskExecutor(agent_callback)
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示",
            timeout=1  # 1 秒超时
        )
        
        result = await executor.execute(task)
        
        assert result.status == TaskStatus.TIMEOUT
        assert "超时" in result.error
    
    @pytest.mark.asyncio
    async def test_execute_failure(self):
        """测试执行失败"""
        async def agent_callback(prompt: str) -> str:
            raise Exception("执行错误")
        
        executor = TaskExecutor(agent_callback)
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示"
        )
        
        result = await executor.execute(task)
        
        assert result.status == TaskStatus.FAILURE
        assert "执行错误" in result.error
    
    @pytest.mark.asyncio
    async def test_execute_retry(self):
        """测试重试机制"""
        call_count = 0
        
        async def agent_callback(prompt: str) -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("失败")
            return "成功"
        
        executor = TaskExecutor(agent_callback)
        
        task = CronTask(
            task_id="test_task",
            schedule="0 8 * * *",
            prompt="测试提示",
            max_retries=3,
            retry_delay=0.1
        )
        
        result = await executor.execute(task)
        
        assert result.status == TaskStatus.SUCCESS
        assert result.retry_count == 2
        assert call_count == 3


class TestTaskHistory:
    """测试 TaskHistory"""
    
    def test_add_result(self):
        """测试添加结果"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history_file = Path(tmpdir) / "history.jsonl"
            history = TaskHistory(history_file)
            
            result = TaskExecutionResult(
                task_id="test_task",
                execution_time=datetime.now(),
                status=TaskStatus.SUCCESS,
                result="成功"
            )
            
            history.add_result(result)
            
            assert history_file.exists()
    
    def test_get_history(self):
        """测试获取历史"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history_file = Path(tmpdir) / "history.jsonl"
            history = TaskHistory(history_file)
            
            # 添加多条记录
            for i in range(5):
                result = TaskExecutionResult(
                    task_id=f"task_{i}",
                    execution_time=datetime.now(),
                    status=TaskStatus.SUCCESS
                )
                history.add_result(result)
            
            # 获取所有历史
            results = history.get_history()
            assert len(results) == 5
            
            # 获取特定任务的历史
            results = history.get_history(task_id="task_0")
            assert len(results) == 1
            assert results[0].task_id == "task_0"
    
    def test_get_stats(self):
        """测试获取统计"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history_file = Path(tmpdir) / "history.jsonl"
            history = TaskHistory(history_file)
            
            # 添加不同状态的记录
            for status in [TaskStatus.SUCCESS, TaskStatus.SUCCESS, TaskStatus.FAILURE]:
                result = TaskExecutionResult(
                    task_id="test_task",
                    execution_time=datetime.now(),
                    status=status,
                    duration=1.0
                )
                history.add_result(result)
            
            stats = history.get_stats("test_task")
            
            assert stats['total'] == 3
            assert stats['success'] == 2
            assert stats['failure'] == 1
            assert stats['success_rate'] == pytest.approx(2/3)


class TestCronManager:
    """测试 CronManager"""
    
    @pytest.mark.asyncio
    async def test_add_task(self):
        """测试添加任务"""
        async def agent_callback(prompt: str) -> str:
            return "响应"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            manager = CronManager(
                agent_id="test_agent",
                agent_callback=agent_callback,
                workspace_path=workspace
            )
            
            task = CronTask(
                task_id="test_task",
                schedule="0 8 * * *",
                prompt="测试提示"
            )
            
            await manager.add_task(task)
            
            # 验证任务已添加
            tasks = await manager.list_tasks()
            assert len(tasks) == 1
            assert tasks[0].task_id == "test_task"
            
            # 验证配置文件已创建
            assert manager.config_file.exists()
    
    @pytest.mark.asyncio
    async def test_update_task(self):
        """测试更新任务"""
        async def agent_callback(prompt: str) -> str:
            return "响应"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            manager = CronManager(
                agent_id="test_agent",
                agent_callback=agent_callback,
                workspace_path=workspace
            )
            
            # 添加任务
            task = CronTask(
                task_id="test_task",
                schedule="0 8 * * *",
                prompt="原始提示"
            )
            await manager.add_task(task)
            
            # 更新任务
            task.prompt = "更新后的提示"
            await manager.update_task(task)
            
            # 验证更新
            updated_task = await manager.get_task("test_task")
            assert updated_task.prompt == "更新后的提示"
    
    @pytest.mark.asyncio
    async def test_delete_task(self):
        """测试删除任务"""
        async def agent_callback(prompt: str) -> str:
            return "响应"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            manager = CronManager(
                agent_id="test_agent",
                agent_callback=agent_callback,
                workspace_path=workspace
            )
            
            # 添加任务
            task = CronTask(
                task_id="test_task",
                schedule="0 8 * * *",
                prompt="测试提示"
            )
            await manager.add_task(task)
            
            # 删除任务
            await manager.delete_task("test_task")
            
            # 验证删除
            tasks = await manager.list_tasks()
            assert len(tasks) == 0
    
    @pytest.mark.asyncio
    async def test_enable_disable_task(self):
        """测试启用/禁用任务"""
        async def agent_callback(prompt: str) -> str:
            return "响应"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            manager = CronManager(
                agent_id="test_agent",
                agent_callback=agent_callback,
                workspace_path=workspace
            )
            
            # 添加任务
            task = CronTask(
                task_id="test_task",
                schedule="0 8 * * *",
                prompt="测试提示"
            )
            await manager.add_task(task)
            
            # 禁用任务
            await manager.disable_task("test_task")
            task = await manager.get_task("test_task")
            assert task.enabled is False
            
            # 启用任务
            await manager.enable_task("test_task")
            task = await manager.get_task("test_task")
            assert task.enabled is True
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """测试启动和停止"""
        async def agent_callback(prompt: str) -> str:
            return "响应"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            manager = CronManager(
                agent_id="test_agent",
                agent_callback=agent_callback,
                workspace_path=workspace
            )
            
            await manager.start()
            assert manager.scheduler._running is True
            
            await manager.stop()
            assert manager.scheduler._running is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
