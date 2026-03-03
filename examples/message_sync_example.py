"""
跨平台消息同步示例

演示如何使用消息同步系统实现多平台消息同步。
"""

import asyncio
import logging
from pathlib import Path
import sys

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.aios.adapters import (
    AdapterManager,
    MessageSyncManager,
    TelegramAdapter,
    DiscordAdapter,
    SlackAdapter,
    WhatsAppAdapter,
    AdapterMessage
)
from src.aios.adapters.message_sync import (
    create_broadcast_rule,
    create_mirror_rule,
    create_forward_rule
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def handle_message(message: AdapterMessage):
    """
    处理消息并同步到其他平台
    
    Args:
        message: 适配器消息
    """
    logger.info(f"收到消息: [{message.platform}] {message.user_id} - {message.content[:50]}...")
    
    # 同步消息到其他平台
    results = await sync_manager.sync_message(message)
    
    # 输出同步结果
    if results:
        logger.info(f"消息已同步到: {list(results.keys())}")
        for platform, success in results.items():
            status = "✅" if success else "❌"
            logger.info(f"  {status} {platform}")


async def setup_adapters():
    """设置适配器"""
    import os
    
    # 创建适配器管理器
    adapter_manager = AdapterManager()
    
    # Telegram 适配器
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if telegram_token:
        telegram = TelegramAdapter(
            bot_token=telegram_token,
            agent_callback=handle_message
        )
        await adapter_manager.add_adapter("telegram", telegram)
        logger.info("✅ Telegram 适配器已添加")
    else:
        logger.warning("⚠️ 未配置 Telegram")
    
    # Discord 适配器
    discord_token = os.getenv("DISCORD_BOT_TOKEN")
    if discord_token:
        discord = DiscordAdapter(
            bot_token=discord_token,
            agent_callback=handle_message
        )
        await adapter_manager.add_adapter("discord", discord)
        logger.info("✅ Discord 适配器已添加")
    else:
        logger.warning("⚠️ 未配置 Discord")
    
    # Slack 适配器
    slack_bot_token = os.getenv("SLACK_BOT_TOKEN")
    slack_app_token = os.getenv("SLACK_APP_TOKEN")
    if slack_bot_token and slack_app_token:
        slack = SlackAdapter(
            bot_token=slack_bot_token,
            app_token=slack_app_token,
            agent_callback=handle_message
        )
        await adapter_manager.add_adapter("slack", slack)
        logger.info("✅ Slack 适配器已添加")
    else:
        logger.warning("⚠️ 未配置 Slack")
    
    # WhatsApp 适配器
    whatsapp_phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    whatsapp_verify = os.getenv("WHATSAPP_VERIFY_TOKEN")
    if whatsapp_phone_id and whatsapp_token and whatsapp_verify:
        whatsapp = WhatsAppAdapter(
            phone_number_id=whatsapp_phone_id,
            access_token=whatsapp_token,
            verify_token=whatsapp_verify,
            agent_callback=handle_message
        )
        await adapter_manager.add_adapter("whatsapp", whatsapp)
        logger.info("✅ WhatsApp 适配器已添加")
    else:
        logger.warning("⚠️ 未配置 WhatsApp")
    
    return adapter_manager


def setup_sync_rules(sync_manager: MessageSyncManager):
    """设置同步规则"""
    
    # 规则 1: Telegram 广播到所有平台
    broadcast_rule = create_broadcast_rule(
        name="telegram_broadcast",
        source_platform="telegram",
        target_platforms=["discord", "slack", "whatsapp"],
        user_mapping={
            "telegram": {
                "123456789": {  # 替换为你的 Telegram 用户 ID
                    "discord": "987654321",  # 替换为你的 Discord 用户 ID
                    "slack": "U123ABC456",   # 替换为你的 Slack 用户 ID
                    "whatsapp": "+8613800138000"  # 替换为你的 WhatsApp 号码
                }
            }
        }
    )
    sync_manager.add_rule(broadcast_rule)
    logger.info("✅ 添加规则: Telegram 广播")
    
    # 规则 2: Telegram 和 Discord 双向镜像
    mirror_rule = create_mirror_rule(
        name="telegram_discord_mirror",
        platforms=["telegram", "discord"],
        user_mapping={
            "telegram": {
                "123456789": {
                    "discord": "987654321"
                }
            },
            "discord": {
                "987654321": {
                    "telegram": "123456789"
                }
            }
        }
    )
    sync_manager.add_rule(mirror_rule)
    logger.info("✅ 添加规则: Telegram-Discord 镜像")
    
    # 规则 3: WhatsApp 重要消息转发到 Slack
    forward_rule = create_forward_rule(
        name="whatsapp_to_slack_important",
        source_platform="whatsapp",
        target_platform="slack",
        user_mapping={
            "whatsapp": {
                "+8613800138000": {
                    "slack": "U123ABC456"
                }
            }
        },
        filters={
            "keywords": ["重要", "紧急", "urgent", "important"]
        }
    )
    sync_manager.add_rule(forward_rule)
    logger.info("✅ 添加规则: WhatsApp 重要消息转发")


async def monitor_sync_stats(sync_manager: MessageSyncManager):
    """监控同步统计"""
    while True:
        await asyncio.sleep(60)  # 每分钟输出一次
        
        stats = sync_manager.get_sync_stats()
        
        logger.info("\n" + "="*50)
        logger.info("📊 同步统计")
        logger.info(f"总同步次数: {stats['total_syncs']}")
        logger.info(f"活跃规则: {stats['active_rules']}/{stats['total_rules']}")
        
        if stats['platform_stats']:
            logger.info("\n按平台统计:")
            for platform, data in stats['platform_stats'].items():
                logger.info(f"  {platform}:")
                logger.info(f"    发送: {data['sent']}")
                logger.info(f"    成功: {data['success']}")
                logger.info(f"    失败: {data['failed']}")
                if data['sent'] > 0:
                    success_rate = data['success'] / data['sent'] * 100
                    logger.info(f"    成功率: {success_rate:.1f}%")
        
        logger.info("="*50 + "\n")


async def main():
    """主函数"""
    global sync_manager
    
    logger.info("🚀 启动跨平台消息同步系统")
    logger.info("")
    
    # 设置适配器
    logger.info("📱 设置适配器...")
    adapter_manager = await setup_adapters()
    
    if not adapter_manager.adapters:
        logger.error("❌ 没有可用的适配器！")
        logger.info("\n请设置以下环境变量：")
        logger.info("  TELEGRAM_BOT_TOKEN")
        logger.info("  DISCORD_BOT_TOKEN")
        logger.info("  SLACK_BOT_TOKEN")
        logger.info("  SLACK_APP_TOKEN")
        logger.info("  WHATSAPP_PHONE_NUMBER_ID")
        logger.info("  WHATSAPP_ACCESS_TOKEN")
        logger.info("  WHATSAPP_VERIFY_TOKEN")
        return
    
    # 创建同步管理器
    logger.info("\n🔄 设置同步管理器...")
    sync_manager = MessageSyncManager(adapter_manager)
    
    # 设置同步规则
    logger.info("\n📋 设置同步规则...")
    setup_sync_rules(sync_manager)
    
    # 启动所有适配器
    logger.info("\n▶️ 启动适配器...")
    await adapter_manager.start_all()
    
    # 启动同步管理器
    sync_manager.start()
    
    logger.info("\n✅ 消息同步系统已启动！")
    logger.info(f"活跃平台: {len(adapter_manager.adapters)}")
    logger.info(f"同步规则: {len(sync_manager.rules)}")
    logger.info("\n按 Ctrl+C 停止\n")
    
    # 启动监控任务
    monitor_task = asyncio.create_task(monitor_sync_stats(sync_manager))
    
    # 保持运行
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("\n\n⏹️ 正在停止...")
        
        # 取消监控任务
        monitor_task.cancel()
        try:
            await monitor_task
        except asyncio.CancelledError:
            pass
        
        # 停止同步管理器
        sync_manager.stop()
        
        # 停止所有适配器
        await adapter_manager.stop_all()
        
        # 输出最终统计
        logger.info("\n📊 最终统计:")
        stats = sync_manager.get_sync_stats()
        logger.info(f"总同步次数: {stats['total_syncs']}")
        
        logger.info("\n✅ 已停止")


if __name__ == "__main__":
    # 运行
    asyncio.run(main())
