# Heartbeat 主动唤醒系统

定时主动检查和报告机制，让 AI 助手能够主动提醒用户。

## 特性

- **定时唤醒**: 按配置的间隔自动执行检查
- **活跃时间**: 只在指定时间段内执行检查
- **检查清单**: 基于 Markdown 文件的检查项目
- **回调机制**: 灵活的回调函数处理检查结果
- **多实例管理**: 支持管理多个心跳实例
- **HEARTBEAT_OK**: 一切正常时的标准响应

## 快速开始

```python
from pathlib import Path
from aios.heartbeat.proactive_heartbeat import ProactiveHeartbeat

# 定义回调函数
async def heartbeat_callback(checklist: str) -> str:
    # 执行检查逻辑
    # ...
    return "HEARTBEAT_OK"

# 创建心跳实例
workspace = Path("./workspace")
heartbeat = ProactiveHeartbeat(
    workspace_path=workspace,
    interval="30m",  # 30 分钟
    active_hours=("08:00", "22:00"),  # 8:00 - 22:00
    callback=heartbeat_callback
)

# 启动心跳
await heartbeat.start()

# 停止心跳
await heartbeat.stop()
```

## API 参考

### ProactiveHeartbeat

#### `__init__(workspace_path, interval, active_hours, checklist_file, callback)`

创建心跳实例。

**参数**:
- `workspace_path` (Path): 工作空间路径
- `interval` (str): 检查间隔，如 "30s", "30m", "1h"
- `active_hours` (Tuple[str, str], optional): 活跃时间段，如 ("08:00", "22:00")
- `checklist_file` (str): 检查清单文件名，默认 "HEARTBEAT.md"
- `callback` (Callable, optional): 心跳回调函数

#### `async start()`

启动心跳系统。

#### `async stop()`

停止心跳系统。

#### `async run_heartbeat() -> dict`

手动执行一次心跳检查。

**返回**: 包含检查结果的字典

#### `is_running() -> bool`

检查心跳系统是否在运行。

#### `async get_status() -> dict`

获取心跳系统状态。

**返回**: 包含状态信息的字典

### HeartbeatManager

#### `add_heartbeat(name, workspace_path, interval, active_hours, checklist_file, callback) -> ProactiveHeartbeat`

添加心跳实例。

**参数**:
- `name` (str): 心跳名称
- 其他参数同 ProactiveHeartbeat

**返回**: 心跳实例

#### `get_heartbeat(name) -> Optional[ProactiveHeartbeat]`

获取心跳实例。

#### `remove_heartbeat(name) -> bool`

移除心跳实例。

#### `async start_all()`

启动所有心跳。

#### `async stop_all()`

停止所有心跳。

#### `async get_all_status() -> dict`

获取所有心跳状态。

## HEARTBEAT.md 结构

```markdown
# 心跳检查清单

## 检查项目

### 1. 消息检查
- 检查是否有新的重要消息
- 查看未读通知

### 2. 日程检查
- 查看日历上的下一个事件
- 检查即将到来的会议

### 3. 系统监控
- 检查系统资源使用情况
- 监控磁盘空间

## 响应规则

如果一切正常，返回: HEARTBEAT_OK
如果有需要注意的事项，返回具体的提醒信息。
```

## 使用场景

### 1. 定时提醒

```python
async def reminder_callback(checklist: str) -> str:
    # 检查日历
    next_event = check_calendar()
    
    if next_event and next_event.is_soon():
        return f"提醒: {next_event.title} 将在 {next_event.time} 开始"
    
    return "HEARTBEAT_OK"

heartbeat = ProactiveHeartbeat(
    workspace_path=workspace,
    interval="15m",
    callback=reminder_callback
)
```

### 2. 系统监控

```python
async def monitor_callback(checklist: str) -> str:
    # 检查系统资源
    cpu = get_cpu_usage()
    memory = get_memory_usage()
    disk = get_disk_usage()
    
    if cpu > 90 or memory > 90 or disk > 90:
        return f"告警: CPU {cpu}%, 内存 {memory}%, 磁盘 {disk}%"
    
    return "HEARTBEAT_OK"

heartbeat = ProactiveHeartbeat(
    workspace_path=workspace,
    interval="5m",
    callback=monitor_callback
)
```

### 3. 任务检查

```python
async def task_callback(checklist: str) -> str:
    # 检查待办事项
    overdue_tasks = get_overdue_tasks()
    
    if overdue_tasks:
        return f"提醒: 有 {len(overdue_tasks)} 个任务已过期"
    
    return "HEARTBEAT_OK"

heartbeat = ProactiveHeartbeat(
    workspace_path=workspace,
    interval="1h",
    active_hours=("09:00", "18:00"),
    callback=task_callback
)
```

### 4. 多心跳管理

```python
manager = HeartbeatManager()

# 添加多个心跳
manager.add_heartbeat("reminder", workspace, "15m", callback=reminder_callback)
manager.add_heartbeat("monitor", workspace, "5m", callback=monitor_callback)
manager.add_heartbeat("task", workspace, "1h", callback=task_callback)

# 启动所有心跳
await manager.start_all()

# 获取所有状态
status = await manager.get_all_status()

# 停止所有心跳
await manager.stop_all()
```

## 时间间隔格式

支持以下格式：
- `"30s"` - 30 秒
- `"5m"` - 5 分钟
- `"1h"` - 1 小时
- `"2h"` - 2 小时

## 活跃时间

活跃时间使用 24 小时制：
- `("08:00", "22:00")` - 8:00 到 22:00
- `("09:00", "18:00")` - 9:00 到 18:00
- `("00:00", "23:59")` - 全天
- `None` - 无限制

跨越午夜的时间段也支持：
- `("22:00", "08:00")` - 22:00 到次日 8:00

## 回调函数

回调函数签名：

```python
async def callback(checklist: str) -> str:
    """
    Args:
        checklist: 检查清单内容
        
    Returns:
        检查结果字符串
        - "HEARTBEAT_OK" 表示一切正常
        - 其他字符串表示需要提醒的内容
    """
    pass
```

## 最佳实践

1. **合理设置间隔**: 根据检查的重要性和频率设置间隔
2. **使用活跃时间**: 避免在休息时间打扰用户
3. **简洁的检查清单**: 保持检查清单简洁明了
4. **快速的回调**: 回调函数应该快速执行，避免阻塞
5. **错误处理**: 在回调函数中处理可能的错误
6. **日志记录**: 记录重要的检查结果和告警

## 性能考虑

- **间隔设置**: 建议最小间隔 30 秒
- **回调执行**: 回调函数应在 5 秒内完成
- **并发心跳**: 支持多个心跳实例并发运行
- **资源占用**: 每个心跳实例占用约 1MB 内存

## 故障排除

### 心跳不执行

检查：
1. 心跳是否已启动 (`is_running()`)
2. 当前是否在活跃时间内 (`get_status()`)
3. 回调函数是否有错误

### 回调函数错误

回调函数中的错误会被捕获并记录，不会导致心跳停止。检查日志了解详情。

### 时间间隔不准确

心跳使用 `asyncio.sleep()`，可能有轻微的时间偏差（通常 < 1 秒）。

## 示例

完整示例请参考 `examples/heartbeat_example.py`。

## 与其他系统集成

### 与 Markdown 记忆层集成

```python
from aios.memory.markdown_memory import MarkdownMemory

async def memory_callback(checklist: str) -> str:
    # 记录心跳检查
    await memory.append_daily(
        f"心跳检查: {datetime.now()}",
        "系统日志"
    )
    
    return "HEARTBEAT_OK"
```

### 与 Agent 集成

```python
async def agent_callback(checklist: str) -> str:
    # 让 Agent 执行检查
    result = await agent.execute(checklist)
    
    if "HEARTBEAT_OK" in result:
        return "HEARTBEAT_OK"
    else:
        return result
```

## 许可证

MIT License
