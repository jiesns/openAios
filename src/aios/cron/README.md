# AIOS v2 - Cron 定时任务系统

基于标准 Cron 表达式的精确时间调度系统，为 AIOS v2 提供定时任务能力。

## 功能特性

- ✅ 标准 Cron 表达式支持（五段式和六段式）
- ✅ 多任务并发调度
- ✅ 时区感知
- ✅ 失败重试机制
- ✅ 执行历史记录
- ✅ 任务启用/禁用
- ✅ 异步执行
- ✅ 配置持久化

## 快速开始

### 基本使用

```python
from aios.cron import CronManager
from pathlib import Path

# 定义代理回调函数
async def agent_callback(prompt: str) -> str:
    # 处理任务提示
    return f"Processed: {prompt}"

# 创建管理器
manager = CronManager(
    agent_id="my_agent",
    agent_callback=agent_callback,
    workspace_path=Path("./workspace")
)

# 初始化
await manager.initialize()

# 添加任务
task = await manager.add_task(
    schedule="0 8 * * *",  # 每天 8:00
    prompt="生成今日摘要",
    name="每日摘要",
    timezone="Asia/Shanghai"
)

# 列出所有任务
tasks = await manager.list_tasks()

# 查看执行历史
history = await manager.get_task_history(task.task_id)

# 关闭
await manager.shutdown()
```

### Cron 表达式格式

五段式格式：`分 时 日 月 周`

```
0 8 * * *      # 每天 8:00
*/30 * * * *   # 每 30 分钟
0 9-17 * * 1-5 # 工作日 9:00-17:00 每小时
0 0 1 * *      # 每月 1 号 0:00
```

六段式格式：`秒 分 时 日 月 周`

```
0 0 8 * * *    # 每天 8:00:00
*/10 * * * * * # 每 10 秒
```

## 核心组件

### CronManager

任务管理器，提供任务的增删改查接口。

```python
# 添加任务
task = await manager.add_task(
    schedule="0 8 * * *",
    prompt="任务提示",
    name="任务名称",
    description="任务描述",
    timezone="Asia/Shanghai",
    max_retries=2,
    retry_delay=60,
    timeout=300
)

# 更新任务
await manager.update_task(
    task.task_id,
    schedule="0 9 * * *",
    enabled=True
)

# 删除任务
await manager.delete_task(task.task_id)

# 启用/禁用任务
await manager.enable_task(task.task_id)
await manager.disable_task(task.task_id)

# 获取任务
task = await manager.get_task(task.task_id)

# 列出所有任务
tasks = await manager.list_tasks()

# 获取下次执行时间
next_run = await manager.get_next_run(task.task_id)
```

### CronScheduler

调度器，负责解析 Cron 表达式并在指定时间触发任务。

```python
from aios.cron import CronScheduler

scheduler = CronScheduler()

# 设置任务触发回调
async def on_task_triggered(task):
    print(f"Task {task.task_id} triggered")

scheduler.set_task_callback(on_task_triggered)

# 添加任务
scheduler.add_task(task)

# 启动调度器
await scheduler.start()

# 停止调度器
await scheduler.stop()
```

### TaskExecutor

执行器，负责执行任务并处理超时、重试。

```python
from aios.cron import TaskExecutor

executor = TaskExecutor(
    agent_callback=agent_callback,
    notification_callback=notification_callback
)

# 执行任务
result = await executor.execute(task)
```

### TaskHistory

历史记录管理器，负责记录和查询任务执行历史。

```python
from aios.cron import TaskHistory
from pathlib import Path

history = TaskHistory(Path("./workspace/CRON_HISTORY.jsonl"))

# 记录执行结果
await history.record(result)

# 查询历史
results = await history.get_history(task_id="task_id", limit=100)

# 获取统计信息
stats = await history.get_task_stats("task_id")

# 清除历史
await history.clear_history(task_id="task_id")
```

## 任务配置

### CronTask 模型

```python
from aios.cron import CronTask

task = CronTask(
    task_id="unique_id",           # 唯一任务 ID
    schedule="0 8 * * *",          # Cron 表达式
    prompt="任务提示",              # 任务提示
    name="任务名称",                # 任务名称（可选）
    description="任务描述",         # 任务描述（可选）
    timezone="Asia/Shanghai",      # 时区
    enabled=True,                  # 是否启用
    max_retries=2,                 # 最大重试次数
    retry_delay=60,                # 重试延迟（秒）
    timeout=300,                   # 执行超时（秒）
    notify_on_success=False,       # 成功时通知
    notify_on_failure=True         # 失败时通知
)
```

### 配置文件格式

任务配置保存在 `CRON_TASKS.json` 文件中：

```json
{
  "version": "1.0",
  "agent_id": "my_agent",
  "tasks": [
    {
      "task_id": "daily_summary",
      "name": "每日摘要",
      "schedule": "0 8 * * *",
      "prompt": "生成今日摘要",
      "timezone": "Asia/Shanghai",
      "enabled": true,
      "max_retries": 2,
      "retry_delay": 60,
      "timeout": 300
    }
  ]
}
```

## 执行历史

执行历史保存在 `CRON_HISTORY.jsonl` 文件中（每行一条 JSON 记录）：

```json
{"task_id": "daily_summary", "execution_time": "2026-03-01T08:00:00", "status": "success", "result": "...", "duration": 2.5}
{"task_id": "daily_summary", "execution_time": "2026-03-02T08:00:00", "status": "success", "result": "...", "duration": 2.3}
```

### 查询历史

```python
# 获取任务历史
history = await manager.get_task_history(task_id="daily_summary", limit=10)

for result in history:
    print(f"Time: {result.execution_time}")
    print(f"Status: {result.status}")
    print(f"Duration: {result.duration}s")
    print(f"Result: {result.result}")
```

### 统计信息

```python
# 获取任务统计
stats = await manager.get_task_stats("daily_summary")

print(f"Total executions: {stats['total_executions']}")
print(f"Success rate: {stats['success_rate']:.2%}")
print(f"Average duration: {stats['avg_duration']:.2f}s")
```

## 通知回调

可以设置通知回调函数，在任务执行完成后接收通知：

```python
async def notification_callback(task_id: str, result: TaskExecutionResult):
    if result.status == TaskStatus.SUCCESS:
        print(f"Task {task_id} succeeded")
    else:
        print(f"Task {task_id} failed: {result.error}")

manager = CronManager(
    agent_id="my_agent",
    agent_callback=agent_callback,
    workspace_path=Path("./workspace"),
    notification_callback=notification_callback
)
```

## 时区支持

系统支持 IANA 时区标识符：

```python
# 使用上海时区
task = await manager.add_task(
    schedule="0 8 * * *",
    prompt="任务提示",
    timezone="Asia/Shanghai"
)

# 使用纽约时区
task = await manager.add_task(
    schedule="0 9 * * *",
    prompt="任务提示",
    timezone="America/New_York"
)

# 使用 UTC 时区（默认）
task = await manager.add_task(
    schedule="0 10 * * *",
    prompt="任务提示",
    timezone="UTC"
)
```

## 失败重试

任务执行失败时可以自动重试：

```python
task = await manager.add_task(
    schedule="0 8 * * *",
    prompt="任务提示",
    max_retries=3,        # 最多重试 3 次
    retry_delay=60        # 每次重试间隔 60 秒
)
```

## 与 Heartbeat 的区别

| 特性 | Cron | Heartbeat |
|------|------|-----------|
| 触发方式 | 固定时间点 | 周期性间隔 |
| 表达式 | Cron 表达式 | 间隔秒数 |
| 适用场景 | 每天 8:00 生成报告 | 每 30 分钟检查一次 |
| 时区支持 | ✅ | ❌ |
| 精确度 | 秒级 | 秒级 |

## 最佳实践

1. **合理设置超时时间**：根据任务复杂度设置合适的超时时间
2. **使用重试机制**：对于可能失败的任务，设置合理的重试次数
3. **监控执行历史**：定期查看执行历史，及时发现问题
4. **使用有意义的任务名称**：便于管理和识别任务
5. **设置通知回调**：及时了解任务执行状态
6. **定期清理历史**：避免历史文件过大

## 依赖

- `croniter`: Cron 表达式解析
- `pytz`: 时区支持

安装依赖：

```bash
pip install croniter pytz
```

## 示例

查看 `examples/cron_example.py` 获取完整示例。

## 许可证

MIT License
