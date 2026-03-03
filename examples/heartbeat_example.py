"""
Heartbeat 主动唤醒系统使用示例

演示如何使用 ProactiveHeartbeat 实现主动检查和提醒。
"""

import asyncio
from pathlib import Path
from aios.heartbeat.proactive_heartbeat import ProactiveHeartbeat, HeartbeatManager


async def basic_usage():
    """基本使用示例"""
    print("=" * 60)
    print("Heartbeat 主动唤醒 - 基本使用")
    print("=" * 60)
    
    # 定义心跳回调函数
    async def heartbeat_callback(checklist: str) -> str:
        """心跳回调函数"""
        print("\n[心跳检查]")
        print(f"检查清单长度: {len(checklist)} 字符")
        
        # 模拟检查
        print("执行检查...")
        await asyncio.sleep(0.5)
        
        # 返回检查结果
        return "HEARTBEAT_OK"
    
    # 创建心跳实例
    workspace = Path("./workspace_demo")
    heartbeat = ProactiveHeartbeat(
        workspace_path=workspace,
        interval="5s",  # 5 秒间隔（演示用）
        callback=heartbeat_callback
    )
    
    print(f"\n✓ 创建心跳实例")
    print(f"  工作空间: {workspace}")
    print(f"  检查间隔: 5 秒")
    print(f"  检查清单: {heartbeat.checklist_file}")
    
    # 获取状态
    status = await heartbeat.get_status()
    print(f"\n初始状态:")
    print(f"  运行中: {status['running']}")
    print(f"  间隔: {status['interval_seconds']} 秒")
    print(f"  活跃时间: {status['active_hours']}")
    print(f"  当前是活跃时间: {status['is_active_time']}")
    
    # 启动心跳
    print(f"\n启动心跳系统...")
    await heartbeat.start()
    
    # 运行 15 秒（3 次心跳）
    print(f"\n运行 15 秒（预期 3 次心跳）...")
    await asyncio.sleep(15)
    
    # 停止心跳
    print(f"\n停止心跳系统...")
    await heartbeat.stop()
    
    print("\n" + "=" * 60)
    print("✓ 基本使用示例完成")
    print("=" * 60)


async def active_hours_example():
    """活跃时间示例"""
    print("\n" + "=" * 60)
    print("Heartbeat 主动唤醒 - 活跃时间")
    print("=" * 60)
    
    async def callback(checklist: str) -> str:
        print("[心跳] 在活跃时间内执行")
        return "HEARTBEAT_OK"
    
    # 创建带活跃时间的心跳
    workspace = Path("./workspace_demo")
    heartbeat = ProactiveHeartbeat(
        workspace_path=workspace,
        interval="3s",
        active_hours=("08:00", "22:00"),  # 8:00 - 22:00
        callback=callback
    )
    
    print(f"\n✓ 创建心跳实例（活跃时间: 08:00-22:00）")
    
    # 检查当前是否在活跃时间
    status = await heartbeat.get_status()
    print(f"\n当前是活跃时间: {status['is_active_time']}")
    
    if status['is_active_time']:
        print("当前在活跃时间内，心跳会正常执行")
    else:
        print("当前不在活跃时间内，心跳会被跳过")
    
    # 手动执行一次心跳
    print(f"\n手动执行心跳检查...")
    result = await heartbeat.run_heartbeat()
    
    print(f"  时间戳: {result['timestamp']}")
    print(f"  活跃: {result['active']}")
    print(f"  跳过: {result['skipped']}")
    print(f"  响应: {result['response']}")
    
    print("\n" + "=" * 60)
    print("✓ 活跃时间示例完成")
    print("=" * 60)


async def custom_checklist_example():
    """自定义检查清单示例"""
    print("\n" + "=" * 60)
    print("Heartbeat 主动唤醒 - 自定义检查清单")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    
    # 创建自定义检查清单
    checklist_file = workspace / "CUSTOM_HEARTBEAT.md"
    checklist_content = """# 自定义心跳检查清单

## 检查项目

### 1. 系统状态
- CPU 使用率
- 内存使用率
- 磁盘空间

### 2. 应用状态
- 服务是否运行
- 日志是否有错误

### 3. 数据状态
- 数据库连接
- 缓存状态

## 响应规则

如果一切正常: HEARTBEAT_OK
如果有问题: 返回具体问题描述
"""
    
    checklist_file.write_text(checklist_content, encoding='utf-8')
    print(f"\n✓ 创建自定义检查清单: {checklist_file}")
    
    # 定义回调函数
    async def custom_callback(checklist: str) -> str:
        print("\n[自定义心跳检查]")
        
        # 模拟检查
        print("检查系统状态...")
        await asyncio.sleep(0.3)
        print("  ✓ CPU: 45%")
        print("  ✓ 内存: 60%")
        print("  ✓ 磁盘: 70%")
        
        print("检查应用状态...")
        await asyncio.sleep(0.3)
        print("  ✓ 服务运行正常")
        print("  ✓ 无错误日志")
        
        print("检查数据状态...")
        await asyncio.sleep(0.3)
        print("  ✓ 数据库连接正常")
        print("  ✓ 缓存状态正常")
        
        return "HEARTBEAT_OK"
    
    # 创建心跳实例
    heartbeat = ProactiveHeartbeat(
        workspace_path=workspace,
        interval="10s",
        checklist_file="CUSTOM_HEARTBEAT.md",
        callback=custom_callback
    )
    
    print(f"\n执行自定义心跳检查...")
    result = await heartbeat.run_heartbeat()
    
    print(f"\n检查结果: {result['response']}")
    
    print("\n" + "=" * 60)
    print("✓ 自定义检查清单示例完成")
    print("=" * 60)


async def manager_example():
    """心跳管理器示例"""
    print("\n" + "=" * 60)
    print("Heartbeat 主动唤醒 - 管理器")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    
    # 创建管理器
    manager = HeartbeatManager()
    print("\n✓ 创建心跳管理器")
    
    # 添加多个心跳
    async def callback1(checklist: str) -> str:
        print("[心跳1] 检查完成")
        return "HEARTBEAT_OK"
    
    async def callback2(checklist: str) -> str:
        print("[心跳2] 检查完成")
        return "HEARTBEAT_OK"
    
    manager.add_heartbeat(
        "heartbeat1",
        workspace,
        interval="5s",
        callback=callback1
    )
    
    manager.add_heartbeat(
        "heartbeat2",
        workspace,
        interval="7s",
        callback=callback2
    )
    
    print("\n✓ 添加 2 个心跳实例")
    
    # 获取所有状态
    status = await manager.get_all_status()
    print(f"\n所有心跳状态:")
    for name, s in status.items():
        print(f"  {name}:")
        print(f"    运行中: {s['running']}")
        print(f"    间隔: {s['interval_seconds']} 秒")
    
    # 启动所有心跳
    print(f"\n启动所有心跳...")
    await manager.start_all()
    
    # 运行 10 秒
    print(f"\n运行 10 秒...")
    await asyncio.sleep(10)
    
    # 停止所有心跳
    print(f"\n停止所有心跳...")
    await manager.stop_all()
    
    print("\n" + "=" * 60)
    print("✓ 管理器示例完成")
    print("=" * 60)


async def alert_example():
    """告警示例"""
    print("\n" + "=" * 60)
    print("Heartbeat 主动唤醒 - 告警")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    
    # 模拟告警场景
    check_count = 0
    
    async def alert_callback(checklist: str) -> str:
        nonlocal check_count
        check_count += 1
        
        print(f"\n[心跳检查 #{check_count}]")
        
        # 模拟第 2 次检查发现问题
        if check_count == 2:
            print("⚠️ 发现问题！")
            print("  - 磁盘空间不足（剩余 5%）")
            print("  - 建议清理临时文件")
            return "告警: 磁盘空间不足"
        else:
            print("✓ 一切正常")
            return "HEARTBEAT_OK"
    
    heartbeat = ProactiveHeartbeat(
        workspace_path=workspace,
        interval="3s",
        callback=alert_callback
    )
    
    print("\n✓ 创建心跳实例（带告警）")
    
    # 启动心跳
    await heartbeat.start()
    
    # 运行 10 秒（预期 3-4 次检查）
    print(f"\n运行 10 秒...")
    await asyncio.sleep(10)
    
    # 停止心跳
    await heartbeat.stop()
    
    print("\n" + "=" * 60)
    print("✓ 告警示例完成")
    print("=" * 60)


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("Heartbeat 主动唤醒 - 完整示例")
    print("=" * 60)
    
    # 运行所有示例
    await basic_usage()
    await active_hours_example()
    await custom_checklist_example()
    await manager_example()
    await alert_example()
    
    print("\n" + "=" * 60)
    print("✓ 所有示例完成")
    print("=" * 60)
    print("\n提示:")
    print("  1. 查看 ./workspace_demo/HEARTBEAT.md 了解检查清单")
    print("  2. 编辑检查清单来自定义检查项目")
    print("  3. 在回调函数中实现实际的检查逻辑")
    print("=" * 60)


if __name__ == '__main__':
    asyncio.run(main())
