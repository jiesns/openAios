"""
测试性能监控功能
"""

import sys
import asyncio
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("测试性能监控模块...")

try:
    from aios.monitoring import (
        PerformanceMonitor,
        get_performance_monitor,
        monitor_performance,
        monitor_performance_async,
        setup_logging
    )
    print("✅ 性能监控模块导入成功")
except Exception as e:
    print(f"❌ 性能监控模块导入失败: {e}")
    sys.exit(1)

# 测试基本功能
print("\n测试基本功能...")

# 配置日志
setup_logging(log_level="INFO", console_output=True, detailed=True, colored=True)
print("✅ 日志配置成功")

# 获取性能监控器
monitor = get_performance_monitor()
print(f"✅ 获取性能监控器: {monitor}")

# 测试装饰器
@monitor_performance()
def test_function():
    """测试函数"""
    import time
    time.sleep(0.1)
    return "success"

@monitor_performance_async()
async def test_async_function():
    """测试异步函数"""
    await asyncio.sleep(0.1)
    return "async success"

# 执行测试
print("\n执行测试...")

result = test_function()
print(f"✅ 同步函数测试: {result}")

async def run_async_test():
    result = await test_async_function()
    print(f"✅ 异步函数测试: {result}")

asyncio.run(run_async_test())

# 测试上下文管理器
print("\n测试上下文管理器...")

with monitor.timer("test_context"):
    import time
    time.sleep(0.05)

print("✅ 上下文管理器测试成功")

# 获取统计信息
print("\n获取统计信息...")
stats = monitor.get_all_stats()
print(f"✅ 统计信息: {len(stats)} 个操作")

for name, stat in stats.items():
    if stat:
        print(f"  - {name}: {stat.count} 次调用, 平均 {stat.avg:.4f}s")

# 打印摘要
print("\n性能摘要:")
for name in stats.keys():
    stat = monitor.get_stats(name)
    if stat:
        print(f"{name}:")
        print(f"  调用次数: {stat.count}")
        print(f"  总时间: {stat.total:.4f}s")
        print(f"  平均时间: {stat.avg:.4f}s")
        print(f"  最小时间: {stat.min:.4f}s")
        print(f"  最大时间: {stat.max:.4f}s")
        if stat.p50 > 0:
            print(f"  P50: {stat.p50:.4f}s")
            print(f"  P95: {stat.p95:.4f}s")
            print(f"  P99: {stat.p99:.4f}s")

print("\n" + "=" * 60)
print("✅ 所有测试通过！性能监控功能正常工作。")
print("=" * 60)
