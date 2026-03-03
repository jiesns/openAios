# 监控系统

AIOS v2 的性能监控和结构化日志系统。

## 功能特性

### 性能监控
- ✅ 指标收集和存储
- ✅ 计时器（同步/异步）
- ✅ 统计分析（平均值、百分位数）
- ✅ 回调机制
- ✅ 自动清理过期数据

### 结构化日志
- ✅ JSON 格式日志
- ✅ 多级别日志（DEBUG/INFO/WARNING/ERROR/CRITICAL）
- ✅ 结构化数据支持
- ✅ 文件和控制台输出
- ✅ 日志聚合和统计

## 快速开始

### 性能监控

```python
from aios.monitoring import PerformanceMonitor, timer, record

# 创建监控器
monitor = PerformanceMonitor()

# 记录指标
monitor.record("api_latency", 0.5, {"endpoint": "/users"}, "seconds")

# 使用计时器
with monitor.timer("database_query"):
    # 执行数据库查询
    pass

# 异步计时器
async with monitor.timer("async_operation"):
    await some_async_function()

# 获取统计信息
stats = monitor.get_stats("api_latency")
print(f"平均延迟: {stats.avg}s")
print(f"P95: {stats.p95}s")
```

### 结构化日志

```python
from aios.monitoring import StructuredLogger
from pathlib import Path

# 创建日志记录器
logger = StructuredLogger(
    "my_app",
    log_file=Path("logs/app.log"),
    json_format=True
)

# 记录日志
logger.info("用户登录", user_id=123, ip="192.168.1.1")
logger.error("数据库连接失败", error="timeout", retry_count=3)

# 记录异常
try:
    risky_operation()
except Exception as e:
    logger.exception("操作失败", operation="risky_operation")
```

## API 参考

### PerformanceMonitor

#### 初始化

```python
monitor = PerformanceMonitor(
    max_history=1000,      # 最大历史记录数
    retention_hours=24     # 数据保留时间（小时）
)
```

#### 记录指标

```python
monitor.record(
    name="metric_name",    # 指标名称
    value=1.5,            # 指标值
    tags={"key": "value"}, # 标签（可选）
    unit="seconds"        # 单位（可选）
)
```

#### 计时器

```python
# 上下文管理器
with monitor.timer("operation_name", tags={"type": "read"}):
    # 执行操作
    pass

# 异步上下文管理器
async with monitor.timer("async_operation"):
    await async_function()

# 手动计时
monitor.start_timer("manual_timer")
# 执行操作
monitor.stop_timer("manual_timer")
```

#### 获取统计

```python
stats = monitor.get_stats("metric_name")
# stats.count  - 记录数
# stats.total  - 总和
# stats.min    - 最小值
# stats.max    - 最大值
# stats.avg    - 平均值
# stats.p50    - 中位数
# stats.p95    - 95 百分位数
# stats.p99    - 99 百分位数
```

#### 获取指标历史

```python
from datetime import datetime, timedelta

# 获取所有指标
metrics = monitor.get_metrics("metric_name")

# 获取最近 1 小时的指标
since = datetime.now() - timedelta(hours=1)
metrics = monitor.get_metrics("metric_name", since=since)
```

#### 回调机制

```python
def on_metric(metric):
    print(f"新指标: {metric.name} = {metric.value}")

monitor.add_callback(on_metric)
```

#### 启动和停止

```python
# 启动监控器（启动清理任务）
await monitor.start()

# 停止监控器
await monitor.stop()

# 重置所有数据
monitor.reset()
```

### StructuredLogger

#### 初始化

```python
from pathlib import Path

logger = StructuredLogger(
    name="logger_name",           # 日志记录器名称
    level=logging.INFO,           # 日志级别
    log_file=Path("logs/app.log"), # 日志文件（可选）
    json_format=True              # 是否使用 JSON 格式
)
```

#### 记录日志

```python
# 不同级别的日志
logger.debug("调试信息", **kwargs)
logger.info("信息", **kwargs)
logger.warning("警告", **kwargs)
logger.error("错误", **kwargs)
logger.critical("严重错误", **kwargs)

# 记录异常
try:
    risky_operation()
except Exception:
    logger.exception("操作失败", operation="risky")
```

### LogAggregator

#### 使用日志聚合器

```python
from aios.monitoring import get_aggregator

aggregator = get_aggregator()

# 添加日志
aggregator.add_log({
    'timestamp': datetime.now().isoformat(),
    'level': 'INFO',
    'message': 'test'
})

# 获取日志
logs = aggregator.get_logs(
    level='ERROR',  # 按级别过滤（可选）
    since=datetime.now() - timedelta(hours=1),  # 按时间过滤（可选）
    limit=100       # 限制数量
)

# 获取统计
stats = aggregator.get_stats()
# stats['total'] - 总日志数
# stats['by_level'] - 按级别统计

# 清空日志
aggregator.clear()
```

### 全局函数

```python
from aios.monitoring import get_monitor, record, timer

# 获取全局监控器
monitor = get_monitor()

# 使用全局监控器记录指标
record("metric_name", 1.5, {"tag": "value"}, "seconds")

# 使用全局计时器
with timer("operation_name"):
    # 执行操作
    pass
```

## 使用场景

### 1. API 性能监控

```python
from aios.monitoring import PerformanceMonitor

monitor = PerformanceMonitor()

async def handle_request(endpoint: str):
    with monitor.timer("api_request", tags={"endpoint": endpoint}):
        # 处理请求
        response = await process_request()
        
        # 记录响应大小
        monitor.record(
            "response_size",
            len(response),
            {"endpoint": endpoint},
            "bytes"
        )
        
        return response

# 定期检查性能
stats = monitor.get_stats("api_request")
if stats.p95 > 1.0:  # P95 超过 1 秒
    logger.warning("API 响应慢", p95=stats.p95)
```

### 2. 数据库查询监控

```python
async def query_database(sql: str):
    with monitor.timer("db_query", tags={"type": "select"}):
        result = await db.execute(sql)
        
        # 记录结果数量
        monitor.record(
            "db_result_count",
            len(result),
            {"type": "select"}
        )
        
        return result
```

### 3. 结构化日志记录

```python
from aios.monitoring import StructuredLogger

logger = StructuredLogger("app", log_file=Path("logs/app.log"))

# 记录用户操作
logger.info(
    "用户操作",
    user_id=user.id,
    action="login",
    ip=request.ip,
    user_agent=request.user_agent
)

# 记录错误
logger.error(
    "支付失败",
    order_id=order.id,
    amount=order.amount,
    error_code=error.code,
    error_message=str(error)
)
```

### 4. 性能回调和告警

```python
def alert_on_slow_operation(metric):
    if metric.value > 5.0:  # 超过 5 秒
        logger.warning(
            "操作缓慢",
            operation=metric.name,
            duration=metric.value,
            tags=metric.tags
        )

monitor.add_callback(alert_on_slow_operation)
```

## 最佳实践

### 1. 指标命名

使用清晰、一致的命名规范：

```python
# 好的命名
monitor.record("api_request_duration", 0.5)
monitor.record("db_query_count", 10)
monitor.record("cache_hit_rate", 0.95)

# 避免的命名
monitor.record("time", 0.5)  # 太模糊
monitor.record("x", 10)      # 无意义
```

### 2. 使用标签

使用标签区分不同的指标维度：

```python
monitor.record(
    "api_request_duration",
    0.5,
    tags={
        "endpoint": "/users",
        "method": "GET",
        "status": "200"
    }
)
```

### 3. 合理设置保留时间

根据需求设置数据保留时间：

```python
# 短期监控（1 小时）
short_term = PerformanceMonitor(retention_hours=1)

# 长期监控（7 天）
long_term = PerformanceMonitor(retention_hours=168)
```

### 4. 结构化日志数据

在日志中包含足够的上下文信息：

```python
logger.info(
    "订单创建",
    order_id=order.id,
    user_id=user.id,
    amount=order.amount,
    items_count=len(order.items),
    payment_method=order.payment_method
)
```

### 5. 异常处理

始终记录异常的完整上下文：

```python
try:
    result = process_order(order)
except Exception as e:
    logger.exception(
        "订单处理失败",
        order_id=order.id,
        user_id=user.id,
        error_type=type(e).__name__
    )
    raise
```

## 性能考虑

### 1. 内存使用

监控器会在内存中保留指标历史，注意控制：

```python
# 限制历史记录数
monitor = PerformanceMonitor(
    max_history=1000,      # 每个指标最多 1000 条记录
    retention_hours=24     # 保留 24 小时
)
```

### 2. 日志文件大小

使用日志轮转避免文件过大：

```python
import logging
from logging.handlers import RotatingFileHandler

# 使用 Python 的 RotatingFileHandler
handler = RotatingFileHandler(
    "logs/app.log",
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5           # 保留 5 个备份
)
```

### 3. 异步操作

对于高频操作，使用异步计时器：

```python
async def high_frequency_operation():
    async with monitor.timer("operation"):
        await process()
```

## 故障排除

### 问题：指标未记录

检查监控器是否正确初始化：

```python
monitor = PerformanceMonitor()
monitor.record("test", 1.0)
stats = monitor.get_stats("test")
print(stats)  # 应该显示统计信息
```

### 问题：日志文件未创建

确保日志目录存在：

```python
from pathlib import Path

log_file = Path("logs/app.log")
log_file.parent.mkdir(parents=True, exist_ok=True)

logger = StructuredLogger("app", log_file=log_file)
```

### 问题：计时器未工作

确保使用上下文管理器：

```python
# 正确
with monitor.timer("operation"):
    do_something()

# 错误 - 不会记录时间
timer = monitor.timer("operation")
do_something()
```

## 集成示例

### 与 AIOS 集成

```python
from aios import AIOS
from aios.monitoring import PerformanceMonitor, StructuredLogger

# 创建监控器和日志记录器
monitor = PerformanceMonitor()
logger = StructuredLogger("aios", log_file=Path("logs/aios.log"))

# 创建 AIOS 实例
aios = AIOS()

# 监控 AIOS 操作
async def monitored_chat(message: str):
    with monitor.timer("aios_chat"):
        logger.info("开始对话", message=message)
        
        try:
            response = await aios.chat(message)
            
            logger.info(
                "对话完成",
                message=message,
                response_length=len(response)
            )
            
            return response
            
        except Exception as e:
            logger.exception("对话失败", message=message)
            raise
```

## 相关文档

- [性能监控指南](../../docs/PERFORMANCE_MONITORING.md)
- [API 参考](../../docs/api-reference.md)
- [开发者指南](../../docs/developer-guide.md)

## 许可证

MIT License
