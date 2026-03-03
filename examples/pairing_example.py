"""配对系统使用示例"""

import asyncio
import logging
from pathlib import Path

from aios.pairing import PairingSystem, PairingMiddleware, MessageTemplates

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def send_message_mock(user_id: str, text: str):
    """模拟发送消息的回调函数"""
    print(f"\n📨 发送消息给用户 {user_id}:")
    print(f"{text}\n")


async def main():
    """主函数"""
    print("=" * 60)
    print("DM 配对安全系统示例")
    print("=" * 60)
    
    # 1. 初始化配对系统
    print("\n1. 初始化配对系统...")
    storage_path = Path("data/pairing")
    pairing_system = PairingSystem(
        storage_path=storage_path,
        default_policy="pairing",
        code_expiry_hours=24
    )
    await pairing_system.initialize()
    print("✅ 配对系统初始化完成")
    
    # 2. 创建中间件
    print("\n2. 创建配对中间件...")
    templates = MessageTemplates(language="zh")
    middleware = PairingMiddleware(pairing_system, templates)
    print("✅ 中间件创建完成")
    
    # 3. 模拟陌生用户发送消息
    print("\n3. 模拟陌生用户发送消息...")
    user_id = "user123"
    channel = "telegram"
    
    allowed = await middleware.process_message(
        user_id=user_id,
        channel=channel,
        message_text="你好！",
        send_message_callback=send_message_mock
    )
    print(f"消息是否通过: {allowed}")
    
    # 4. 查看待审批请求
    print("\n4. 查看待审批请求...")
    pending = await pairing_system.list_pending_requests()
    print(f"待审批请求数量: {len(pending)}")
    for req in pending:
        print(f"  - 配对码: {req['code']}, 用户: {req['user_id']}, 通道: {req['channel']}")
    
    # 5. 批准配对请求
    if pending:
        print("\n5. 批准配对请求...")
        code = pending[0]['code']
        success = await pairing_system.approve_pairing(code, operator="admin")
        print(f"批准结果: {'成功' if success else '失败'}")
        
        # 发送批准通知
        await middleware.send_approval_notification(user_id, send_message_mock)
    
    # 6. 再次发送消息（应该通过）
    print("\n6. 已批准用户再次发送消息...")
    allowed = await middleware.process_message(
        user_id=user_id,
        channel=channel,
        message_text="谢谢！",
        send_message_callback=send_message_mock
    )
    print(f"消息是否通过: {allowed}")
    
    # 7. 测试不同策略
    print("\n7. 测试不同策略...")
    
    # Open 模式
    print("\n  a) 设置为 Open 模式...")
    pairing_system.set_policy(channel, "open", operator="admin")
    allowed = await middleware.process_message(
        user_id="stranger",
        channel=channel,
        message_text="我是陌生人",
        send_message_callback=send_message_mock
    )
    print(f"  Open 模式下陌生人消息是否通过: {allowed}")
    
    # Closed 模式
    print("\n  b) 设置为 Closed 模式...")
    pairing_system.set_policy(channel, "closed", operator="admin")
    allowed = await middleware.process_message(
        user_id="stranger2",
        channel=channel,
        message_text="我也是陌生人",
        send_message_callback=send_message_mock
    )
    print(f"  Closed 模式下陌生人消息是否通过: {allowed}")
    
    # 8. 从白名单移除用户
    print("\n8. 从白名单移除用户...")
    success = await pairing_system.remove_from_whitelist(
        user_id=user_id,
        channel=channel,
        operator="admin"
    )
    print(f"移除结果: {'成功' if success else '失败'}")
    
    # 9. 清理过期请求
    print("\n9. 清理过期请求...")
    cleaned = await pairing_system.cleanup_expired_requests()
    print(f"清理了 {cleaned} 个过期请求")
    
    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
