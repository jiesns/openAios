"""
性能监控系统示例

演示如何使用 AIOS v2 的性能监控和结构化日志功能。
"""

import asyncio
import time
from pathlib import Path
from datetime import datetime, timedelta

from aios.monitoring import (
    PerformanceMonitor,
    StructuredLogger,
    LogAggregator,
    get_monitor,
    record,
    timer
)


def example_basic_monitoring():
    """基础监控示例"""
    print("\n=== 基础监控示例 ===\n")
    
    # 创建监控器
    monitor = PerformanceMonitor()
    
    # 记录指标
    monitor.record("api_latency", 0.5, {"endpoint": "/users"}, "seconds")
    monitor.record("api_latency", 0.3, {"endpoint": "/posts"}, "seconds")
    monitor.record("api_latency", 0.7, {"endpoint": "/users"}, "seconds")
    
    # 获取统计信息
    stats = monitor.get_stats("api_latency")
    print(f"API 延迟统计:")
    print(f"  记录数: {stats.count}")
    print(f"  平均值: {stats.avg:.3f}s")
    print(f"  最小值: {stats.min:.3f}s")
    print(f"  最大值: {stats.max:.3f}s")
    print(f"  P50: {stats.p50:.3f}s")
    print(f"  P95: {stats.p95:.3f}s")


def example_timer():
    """计时器示例"""
    print("\n=== 计时器示例 ===\n")
    
    monitor = PerformanceMonitor()
    
    # 使用上下文管理器计时
    print("执行数据库查询...")
    with monitor.timer("db_query", tags={"type": "select"}):
        time.sleep(0.2)  # 模拟查询
    
    print("执行 API 请求...")
    with monitor.timer("api_request", tags={"endpoint": "/data"}):
        time.sleep(0.1)  # 模拟请求
    
    # 手动计时
    print("执行文件操作...")
    monitor.start_timer("file_operation")
    time.sleep(0.15)  # 模拟文件操作
    monitor.stop_timer("file_operation")
    
    # 显示统计
    for name in ["db_query", "api_request", "file_operation"]:
        stats = monitor.get_stats(name)
        print(f"{name}: {stats.avg:.3f}s")


async def example_async_timer():
    """异步计时器示例"""
    print("\n=== 异步计时器示例 ===\n")
    
    monitor = PerformanceMonitor()
    
    # 异步操作
    async def async_operation(duration: float):
        await asyncio.sleep(duration)
    
    # 使用异步计时器
    print("执行异步操作...")
    async with monitor.timer("async_operation"):
        await async_operation(0.2)
    
    stats = monitor.get_stats("async_operation")
    print(f"异步操作耗时: {stats.avg:.3f}s")


def example_callbacks():
    """回调示例"""
    print("\n=== 回调示例 ===\n")
    
    monitor = PerformanceMonitor()
    
    # 定义回调函数
    def alert_on_slow(metric):
        if metric.value > 0.5:
            print(f"⚠️  警告: {metric.name} 耗时 {metric.value:.3f}s (超过阈值)")
    
    def log_all_metrics(metric):
        print(f"📊 记录: {metric.name} = {metric.value:.3f}{metric.unit}")
    
    # 添加回调
    monitor.add_callback(alert_on_slow)
    monitor.add_callback(log_all_metrics)
    
    # 记录指标（会触发回调）
    print("记录指标...")
    monitor.record("operation_1", 0.3, unit="seconds")
    monitor.record("operation_2", 0.8, unit="seconds")  # 会触发警告
    monitor.record("operation_3", 0.4, unit="seconds")


def example_structured_logging():
    """结构化日志示例"""
    print("\n=== 结构化日志示例 ===\n")
    
    # 创建日志记录器（控制台输出）
    logger = StructuredLogger("example_app", json_format=False)
    
    # 记录不同级别的日志
    logger.debug("调试信息", component="auth", action="validate")
    logger.info("用户登录", user_id=123, ip="192.168.1.1")
    logger.warning("缓存未命中", cache_key="user:123", miss_count=5)
    logger.error("数据库连接失败", error="timeout", retry_count=3)
    
    print("\n记录异常...")
    try:
        # 模拟异常
        result = 1 / 0
    except Exception:
        logger.exception("计算错误", operation="division")


def example_json_logging():
    """JSON 格式日志示例"""
    print("\n=== JSON 格式日志示例 ===\n")
    
    # 创建临时日志文件
    log_file = Path("logs/example.log")
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 创建 JSON 格式日志记录器
    logger = StructuredLogger(
        "json_app",
        log_file=log_file,
        json_format=True
    )
    
    # 记录结构化日志
    logger.info(
        "订单创建",
        order_id="ORD-12345",
        user_id=123,
        amount=99.99,
        items_count=3,
        payment_method="credit_card"
    )
    
    logger.info(
        "支付完成",
        order_id="ORD-12345",
        transaction_id="TXN-67890",
        status="success"
    )
    
    # 关闭处理器
    for handler in logger.logger.handlers:
        handler.close()
    logger.logger.handlers.clear()
    
    # 读取并显示日志文件
    print(f"日志文件内容 ({log_file}):")
    print(log_file.read_text(encoding='utf-8'))


def example_log_aggregator():
    """日志聚合器示例"""
    print("\n=== 日志聚合器示例 ===\n")
    
    aggregator = LogAggregator()
    
    # 添加日志
    aggregator.add_log({
        'timestamp': datetime.now().isoformat(),
        'level': 'INFO',
        'message': '应用启动'
    })
    
    aggregator.add_log({
        'timestamp': datetime.now().isoformat(),
        'level': 'INFO',
        'message': '用户登录',
        'user_id': 123
    })
    
    aggregator.add_log({
        'timestamp': datetime.now().isoformat(),
        'level': 'ERROR',
        'message': '数据库错误',
        'error': 'connection timeout'
    })
    
    aggregator.add_log({
        'timestamp': datetime.now().isoformat(),
        'level': 'WARNING',
        'message': '内存使用高',
        'usage': '85%'
    })
    
    # 获取统计
    stats = aggregator.get_stats()
    print(f"日志统计:")
    print(f"  总数: {stats['total']}")
    print(f"  按级别:")
    for level, count in stats['by_level'].items():
        print(f"    {level}: {count}")
    
    # 获取错误日志
    print(f"\n错误日志:")
    error_logs = aggregator.get_logs(level='ERROR')
    for log in error_logs:
        print(f"  {log['message']}: {log.get('error', 'N/A')}")


def example_global_functions():
    """全局函数示例"""
    print("\n=== 全局函数示例 ===\n")
    
    # 使用全局监控器
    record("global_metric", 1.5, {"source": "global"}, "seconds")
    
    with timer("global_operation"):
        time.sleep(0.1)
    
    # 获取全局监控器
    monitor = get_monitor()
    stats = monitor.get_stats("global_metric")
    print(f"全局指标: {stats.avg:.3f}s")
    
    stats = monitor.get_stats("global_operation")
    print(f"全局操作: {stats.avg:.3f}s")


async def example_monitoring_lifecycle():
    """监控器生命周期示例"""
    print("\n=== 监控器生命周期示例 ===\n")
    
    monitor = PerformanceMonitor(retention_hours=1)
    
    # 启动监控器
    print("启动监控器...")
    await monitor.start()
    
    # 记录一些指标
    for i in range(5):
        monitor.record("test_metric", i * 0.1)
        await asyncio.sleep(0.1)
    
    stats = monitor.get_stats("test_metric")
    print(f"记录了 {stats.count} 个指标")
    
    # 停止监控器
    print("停止监控器...")
    await monitor.stop()
    
    # 重置数据
    print("重置监控器...")
    monitor.reset()
    stats = monitor.get_stats("test_metric")
    print(f"重置后: {stats}")


def example_api_monitoring():
    """API 监控示例"""
    print("\n=== API 监控示例 ===\n")
    
    monitor = PerformanceMonitor()
    logger = StructuredLogger("api", json_format=False)
    
    # 模拟 API 请求处理
    def handle_request(endpoint: str, method: str):
        with monitor.timer("api_request", tags={"endpoint": endpoint, "method": method}):
            # 模拟请求处理
            duration = 0.1 + (hash(endpoint) % 10) / 100
            time.sleep(duration)
            
            # 记录日志
            logger.info(
                "API 请求",
                endpoint=endpoint,
                method=method,
                duration=duration
            )
            
            return {"status": "success"}
    
    # 处理多个请求
    endpoints = ["/users", "/posts", "/comments", "/users", "/posts"]
    for endpoint in endpoints:
        handle_request(endpoint, "GET")
    
    # 显示统计
    stats = monitor.get_stats("api_request")
    print(f"\nAPI 请求统计:")
    print(f"  总请求数: {stats.count}")
    print(f"  平均延迟: {stats.avg:.3f}s")
    print(f"  P95 延迟: {stats.p95:.3f}s")


def example_database_monitoring():
    """数据库监控示例"""
    print("\n=== 数据库监控示例 ===\n")
    
    monitor = PerformanceMonitor()
    logger = StructuredLogger("database", json_format=False)
    
    # 模拟数据库查询
    def execute_query(query_type: str, table: str):
        with monitor.timer("db_query", tags={"type": query_type, "table": table}):
            # 模拟查询执行
            duration = 0.05 + (hash(table) % 20) / 1000
            time.sleep(duration)
            
            # 记录结果数量
            result_count = hash(table) % 100
            monitor.record(
                "db_result_count",
                result_count,
                {"type": query_type, "table": table}
            )
            
            logger.info(
                "数据库查询",
                type=query_type,
                table=table,
                duration=duration,
                result_count=result_count
            )
            
            return result_count
    
    # 执行多个查询
    queries = [
        ("SELECT", "users"),
        ("SELECT", "posts"),
        ("INSERT", "comments"),
        ("UPDATE", "users"),
        ("SELECT", "posts")
    ]
    
    for query_type, table in queries:
        execute_query(query_type, table)
    
    # 显示统计
    query_stats = monitor.get_stats("db_query")
    result_stats = monitor.get_stats("db_result_count")
    
    print(f"\n数据库统计:")
    print(f"  查询数: {query_stats.count}")
    print(f"  平均查询时间: {query_stats.avg:.3f}s")
    print(f"  平均结果数: {result_stats.avg:.0f}")


async def main():
    """运行所有示例"""
    print("=" * 60)
    print("AIOS v2 性能监控系统示例")
    print("=" * 60)
    
    # 基础示例
    example_basic_monitoring()
    example_timer()
    await example_async_timer()
    example_callbacks()
    
    # 日志示例
    example_structured_logging()
    example_json_logging()
    example_log_aggregator()
    
    # 高级示例
    example_global_functions()
    await example_monitoring_lifecycle()
    
    # 实际应用示例
    example_api_monitoring()
    example_database_monitoring()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
