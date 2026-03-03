"""配对系统与适配器集成示例"""

import asyncio
import logging
from pathlib import Path

from aios.adapters.base import BaseAdapter, AdapterMessage
from aios.pairing import start_cleanup_task

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class MockAdapter(BaseAdapter):
    """模拟适配器"""
    
    @property
    def platform_name(self) -> str:
        return "mock"
    
    async def start(self) -> None:
        self._running = True
        logger.info("模拟适配器已启动")
    
    async def stop(self) -> None:
        self._running = False
        logger.info("模拟适配器已停止")
    
    async def send_message(self, user_id: str, content: str, **kwargs) -> bool:
        """发送消息"""
        print(f"\n📨 发送消息给 {user_id}:")
        print(f"{content}\n")
        return True
    
    async def simulate_message(self, user_id: str, content: str):
        """模拟接收消息"""
        message = AdapterMessage(
            user_id=user_id,
            content=content,
            platform=self.platform_name
        )
        await self.handle_message(message)


async def mock_agent(message: AdapterMessage) -> str:
    """模拟代理"""
    return f"你好 {message.user_id}！我收到了你的消息：{message.content}"


async def main():
    """主函数"""
    print("=" * 60)
    print("配对系统与适配器集成示例")
    print("=" * 60)
    
    # 1. 创建启用配对的适配器
    print("\n1. 创建启用配对的适配器...")
    adapter = MockAdapter(
        agent_callback=mock_agent,
        pairing_enabled=True,
        pairing_storage_path=Path("data/pairing_demo"),
        pairing_policy="pairing"
    )
    
    # 初始化配对系统
    await adapter.pairing_system.initialize()
    
    # 启动适配器
    await adapter.start()
    print("✅ 适配器已启动（配对功能已启用）")
    
    # 2. 启动自动清理任务
    print("\n2. 启动自动清理任务...")
    cleanup_task = await start_cleanup_task(
        adapter.pairing_system,
        interval_seconds=60  # 每分钟清理一次（演示用）
    )
    print("✅ 自动清理任务已启动")
    
    # 3. 模拟陌生用户发送消息
    print("\n3. 陌生用户 user123 发送消息...")
    await adapter.simulate_message("user123", "你好！")
    
    # 4. 查看待审批请求
    print("\n4. 查看待审批请求...")
    pending = await adapter.pairing_system.list_pending_requests()
    if pending:
        code = pending[0]['code']
        print(f"配对码: {code}")
        
        # 5. 批准配对
        print(f"\n5. 管理员批准配对请求 {code}...")
        success = await adapter.pairing_system.approve_pairing(code, operator="admin")
        print(f"批准结果: {'成功' if success else '失败'}")
        
        # 发送批准通知
        await adapter.pairing_middleware.send_approval_notification(
            "user123",
            lambda uid, text: adapter.send_message(uid, text)
        )
    
    # 6. 已批准用户再次发送消息
    print("\n6. 已批准用户 user123 再次发送消息...")
    await adapter.simulate_message("user123", "谢谢！现在可以对话了吗？")
    
    # 7. 测试 Open 模式
    print("\n7. 切换到 Open 模式...")
    adapter.pairing_system.set_policy("mock", "open", operator="admin")
    print("策略已切换为 Open")
    
    print("\n8. Open 模式下，陌生用户 stranger 发送消息...")
    await adapter.simulate_message("stranger", "我是陌生人")
    
    # 9. 测试 Closed 模式
    print("\n9. 切换到 Closed 模式...")
    adapter.pairing_system.set_policy("mock", "closed", operator="admin")
    print("策略已切换为 Closed")
    
    print("\n10. Closed 模式下，陌生用户 stranger2 发送消息...")
    await adapter.simulate_message("stranger2", "我也是陌生人")
    
    # 10. 显示系统状态
    print("\n11. 系统状态:")
    print(f"   - 待审批请求: {len(await adapter.pairing_system.list_pending_requests())} 个")
    print(f"   - 白名单用户: {len(adapter.pairing_system._whitelist.get('mock', []))} 个")
    print(f"   - 当前策略: {adapter.pairing_system.get_policy('mock')}")
    print(f"   - 清理任务运行中: {cleanup_task.is_running()}")
    
    # 清理
    print("\n12. 停止服务...")
    await cleanup_task.stop()
    await adapter.stop()
    
    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
