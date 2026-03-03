# AIOS v2 性能监控指南

## 概述

AIOS v2 提供了强大的性能监控和详细日志功能，帮助你监控系统性能、诊断问题和优化代码。

---

## 功能特性

### 1. 性能监控

- ⏱️ 自动记录函数执行时间
- 📊 收集详细的性能统计
- 🎯 支持同步和异步函数
- 📈 生成性能报告
- 🔍 追踪活跃操作

### 2. 详细日志

- 🎨 彩色控制台输出
- 📝 详细的日志格式
- 🔄 日志轮转
- 📂 文件和控制台双输出
- 🎚️ 灵活的日志级别控制

### 3. 指标收集

- 📊 Prometheus 格式导出
- 📈 计数器、仪表、直方图
- 🏷️ 支持标签
- 📉 统计分析

---

## 快速开始

### 1. 配置日志系统

```python
from aios.monitoring import setup_logging

# 基础配置
setup_logging(
    log_file="./logs/aios.log",
    log_level="INFO",
    console_output=True
)

# 详细配置（推荐用于开发）
setup_logging(
    log_file="./logs/aios.log",
    log_level="DEBUG",
    console_output=True,
    detailed=True,  # 启用详细格式
    colored=True    # 启用彩色输出
)
```

### 2. 使用性能监控

#### 方法 1: 装饰器（推荐）

```python
from aios.monitoring import monitor_performance, monitor_performance_async

# 监控同步函数
@monitor_performance()
def process_data(data):
    # 处理数据
    return result

# 监控异步函数
@monitor_performance_async()
async def fetch_data(url):
    # 获取数据
    return data

# 记录参数
@monitor_performance(log_args=True)
def calculate(x, y):
    return x + y
```

#### 方法 2: 上下文管理器

```python
from aios.monitoring import get_performance_monitor

monitor = get_performance_monitor()

# 同步代码
with monitor.monitor("operation_name", metadata={"key": "value"}):
    # 执行操作
    pass

# 异步代码
async with monitor.monitor_async("async_operation"):
    # 执行异步操作
    await some_function()
```

#### 方法 3: 手动控制

```python
from aios.monitoring import get_performance_monitor

monitor = get_performance_monitor()

# 开始监控
record = monitor.start_record("my_operation", metadata={"type": "manual"})

try:
    # 执行操作
    do_something()
    
    # 结束监控（成功）
    monitor.end_record("my_operation", success=True)
except Exception as e:
    # 结束监控（失败）
    monitor.end_record("my_operation", success=False, error=str(e))
    raise
```

---

## 详细使用

### 日志配置

#### 日志级别

```python
# DEBUG - 详细的调试信息
setup_logging(log_level="DEBUG")

# INFO - 一般信息（默认）
setup_logging(log_level="INFO")

# WARNING - 警告信息
setup_logging(log_level="WARNING")

# ERROR - 错误信息
setup_logging(log_level="ERROR")

# CRITICAL - 严重错误
setup_logging(log_level="CRITICAL")
```

#### 日志轮转

```python
# 每天轮转
setup_logging(
    log_file="./logs/aios.log",
    log_rotation="daily",
    log_retention=7  # 保留 7 天
)

# 每周轮转
setup_logging(
    log_file="./logs/aios.log",
    log_rotation="weekly",
    log_retention=4  # 保留 4 周
)

# 按大小轮转
setup_logging(
    log_file="./logs/aios.log",
    log_rotation="size",
    log_retention=10  # 保留 10 个文件
)
```

#### 模块级别日志

```python
from aios.monitoring import set_module_log_level

# 设置特定模块的日志级别
set_module_log_level("aios.llm", "DEBUG")
set_module_log_level("aios.gateway", "INFO")
```

#### 动态调整日志级别

```python
from aios.monitoring import enable_debug_logging, disable_debug_logging

# 启用调试日志
enable_debug_logging()

# 执行需要调试的代码
...

# 禁用调试日志
disable_debug_logging()
```

### 性能监控

#### 获取统计信息

```python
from aios.monitoring import get_performance_monitor

monitor = get_performance_monitor()

# 获取所有操作的统计
stats = monitor.get_statistics()

for name, stat in stats.items():
    print(f"操作: {name}")
    print(f"  调用次数: {stat['call_count']}")
    print(f"  总耗时: {stat['total_duration']}")
    print(f"  平均耗时: {stat['avg_duration']}")
    print(f"  错误次数: {stat['error_count']}")
    print(f"  错误率: {stat['error_rate']}")

# 获取特定操作的统计
stat = monitor.get_statistics("my_operation")
```

#### 查看最近的记录

```python
# 获取最近 10 条记录
recent = monitor.get_recent_records(limit=10)

for record in recent:
    print(f"操作: {record['name']}")
    print(f"开始时间: {record['start_time']}")
    print(f"耗时: {record['duration']}")
    print(f"成功: {record['success']}")
```

#### 打印性能摘要

```python
# 打印格式化的性能摘要
monitor.print_summary()
```

输出示例：
```
================================================================================
性能监控摘要
================================================================================
操作名称                                     调用次数       平均耗时         错误率
--------------------------------------------------------------------------------
aios.llm.complete                        100        1.234s       0.00%
aios.skills.execute                      50         0.567s       2.00%
aios.gateway.send_message                200        0.123s       0.50%
================================================================================
```

#### 查看活跃操作

```python
# 获取当前正在执行的操作
active_ops = monitor.get_active_operations()
print(f"活跃操作: {active_ops}")
```

#### 重置监控数据

```python
# 清除所有监控数据
monitor.reset()
```

### 指标收集

#### 使用计数器

```python
from aios.monitoring import inc_counter

# 增加计数器
inc_counter("requests_total")
inc_counter("requests_total", value=5)

# 带标签的计数器
inc_counter("requests_total", labels={"method": "POST", "status": "200"})
```

#### 使用仪表

```python
from aios.monitoring import set_gauge

# 设置仪表值
set_gauge("active_connections", 42)
set_gauge("memory_usage_bytes", 1024 * 1024 * 100)

# 带标签的仪表
set_gauge("queue_size", 10, labels={"queue": "tasks"})
```

#### 使用直方图

```python
from aios.monitoring import observe_histogram

# 记录观测值
observe_histogram("request_duration_seconds", 1.234)
observe_histogram("response_size_bytes", 4096)

# 带标签的直方图
observe_histogram("query_duration", 0.567, labels={"database": "postgres"})
```

#### 导出 Prometheus 指标

```python
from aios.monitoring import get_metrics_collector

metrics = get_metrics_collector()

# 导出 Prometheus 格式
prometheus_text = metrics.export_prometheus()
print(prometheus_text)
```

---

## 实战示例

### 示例 1: 监控 LLM 调用

```python
from aios.monitoring import monitor_performance_async, get_logger

logger = get_logger(__name__)

@monitor_performance_async(log_args=True)
async def call_llm(prompt: str, model: str = "gpt-4"):
    """调用 LLM"""
    logger.info(f"调用 LLM: model={model}")
    
    try:
        # 调用 LLM API
        response = await llm_client.complete(prompt, model=model)
        
        logger.info(f"LLM 响应成功: tokens={response.usage}")
        return response
        
    except Exception as e:
        logger.error(f"LLM 调用失败: {e}")
        raise
```

### 示例 2: 监控技能执行

```python
from aios.monitoring import get_performance_monitor, get_logger

logger = get_logger(__name__)
monitor = get_performance_monitor()

async def execute_skill(skill_id: str, **kwargs):
    """执行技能"""
    
    async with monitor.monitor_async(
        f"skill.{skill_id}",
        metadata={"skill_id": skill_id, "args": str(kwargs)}
    ):
        logger.info(f"开始执行技能: {skill_id}")
        
        try:
            # 执行技能
            result = await skill_system.execute(skill_id, **kwargs)
            
            logger.info(f"技能执行成功: {skill_id}")
            return result
            
        except Exception as e:
            logger.error(f"技能执行失败: {skill_id}, 错误: {e}")
            raise
```

### 示例 3: 监控 Gateway 消息处理

```python
from aios.monitoring import monitor_performance_async, inc_counter, get_logger

logger = get_logger(__name__)

@monitor_performance_async()
async def handle_message(session_id: str, message: str):
    """处理消息"""
    logger.debug(f"收到消息: session={session_id}, length={len(message)}")
    
    # 增加消息计数
    inc_counter("messages_received_total", labels={"session": session_id})
    
    try:
        # 处理消息
        response = await process_message(message)
        
        # 增加成功计数
        inc_counter("messages_processed_total", labels={"status": "success"})
        
        logger.info(f"消息处理成功: session={session_id}")
        return response
        
    except Exception as e:
        # 增加失败计数
        inc_counter("messages_processed_total", labels={"status": "error"})
        
        logger.error(f"消息处理失败: session={session_id}, 错误: {e}")
        raise
```

### 示例 4: 定期打印性能报告

```python
import asyncio
from aios.monitoring import get_performance_monitor, get_logger

logger = get_logger(__name__)
monitor = get_performance_monitor()

async def performance_reporter():
    """定期打印性能报告"""
    while True:
        # 等待 5 分钟
        await asyncio.sleep(300)
        
        logger.info("生成性能报告...")
        
        # 打印性能摘要
        monitor.print_summary()
        
        # 打印活跃操作
        active_ops = monitor.get_active_operations()
        if active_ops:
            logger.warning(f"当前有 {len(active_ops)} 个活跃操作: {active_ops}")

# 在后台运行
asyncio.create_task(performance_reporter())
```

---

## 日志格式

### 简单格式

```
2026-02-12 18:56:38 [INFO] aios.gateway: Gateway 已启动
```

### 详细格式

```
2026-02-12 18:56:38.123 [INFO    ] [aios.gateway:start:45] Gateway 已启动
```

### 彩色格式（控制台）

- DEBUG: 蓝色
- INFO: 绿色
- WARNING: 黄色
- ERROR: 红色
- CRITICAL: 紫色

---

## 性能优化建议

### 1. 选择性监控

不要监控所有函数，只监控关键路径：

```python
# ✅ 好 - 监控关键操作
@monitor_performance()
async def process_user_request(request):
    ...

# ❌ 不好 - 监控简单函数
@monitor_performance()
def add(a, b):
    return a + b
```

### 2. 使用适当的日志级别

```python
# 生产环境
setup_logging(log_level="INFO")

# 开发环境
setup_logging(log_level="DEBUG", detailed=True)

# 性能测试
setup_logging(log_level="WARNING")
```

### 3. 定期清理监控数据

```python
# 每小时清理一次
async def cleanup_task():
    while True:
        await asyncio.sleep(3600)
        monitor.reset()
```

### 4. 限制日志文件大小

```python
setup_logging(
    log_file="./logs/aios.log",
    log_rotation="size",  # 按大小轮转
    log_retention=10      # 保留 10 个文件
)
```

---

## 故障排查

### 问题 1: 日志文件过大

**解决方案**: 启用日志轮转

```python
setup_logging(
    log_file="./logs/aios.log",
    log_rotation="daily",
    log_retention=7
)
```

### 问题 2: 性能监控影响性能

**解决方案**: 减少监控范围

```python
# 只监控关键操作
@monitor_performance()
async def critical_operation():
    ...

# 不监控频繁调用的简单函数
def simple_function():
    ...
```

### 问题 3: 日志太多

**解决方案**: 调整日志级别

```python
# 减少日志输出
setup_logging(log_level="WARNING")

# 或只调整特定模块
set_module_log_level("aios.skills", "WARNING")
```

### 问题 4: 找不到性能瓶颈

**解决方案**: 使用详细日志和性能摘要

```python
# 启用详细日志
setup_logging(log_level="DEBUG", detailed=True)

# 定期打印性能摘要
monitor.print_summary()

# 查看最慢的操作
stats = monitor.get_statistics()
sorted_stats = sorted(
    stats.items(),
    key=lambda x: float(x[1]['avg_duration'].rstrip('s')),
    reverse=True
)
```

---

## 最佳实践

### 1. 分层日志

```python
# 应用层 - INFO
logger.info("用户登录成功")

# 业务层 - DEBUG
logger.debug("验证用户凭证")

# 系统层 - DEBUG
logger.debug("数据库查询: SELECT * FROM users")
```

### 2. 结构化日志

```python
# 使用元数据
with monitor.monitor("operation", metadata={
    "user_id": user_id,
    "action": "login",
    "ip": request.ip
}):
    ...
```

### 3. 错误追踪

```python
try:
    result = await operation()
except Exception as e:
    logger.error(f"操作失败: {e}", exc_info=True)  # 包含堆栈跟踪
    raise
```

### 4. 性能基准

```python
# 设置性能基准
PERFORMANCE_THRESHOLD = 1.0  # 1 秒

@monitor_performance()
async def operation():
    ...

# 检查性能
stat = monitor.get_statistics("operation")
avg_duration = float(stat['avg_duration'].rstrip('s'))

if avg_duration > PERFORMANCE_THRESHOLD:
    logger.warning(f"性能警告: {operation} 平均耗时 {avg_duration}s")
```

---

## 参考

- [用户指南](user-guide.md)
- [API 参考](api-reference.md)
- [示例代码](../examples/performance_monitoring_example.py)

---

**最后更新**: 2026-02-12  
**版本**: 2.0.0
