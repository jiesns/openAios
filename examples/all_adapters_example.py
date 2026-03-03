"""
AIOS v2 所有适配器使用示例

演示如何使用所有通道适配器。
"""

import asyncio
import logging
import os
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def agent_callback(message):
    """简单的代理回调函数"""
    from aios.adapters import AdapterMessage
    
    logger.info(f"[{message.platform}] 收到消息: {message.user_id} - {message.content}")
    
    # 简单的回显
    response = f"您说: {message.content}\n\n这是来自 AIOS 的回复！"
    
    return response


async def run_slack_adapter():
    """运行 Slack 适配器示例"""
    from aios.adapters import SlackAdapter, AdapterManager
    
    bot_token = os.getenv("SLACK_BOT_TOKEN")
    app_token = os.getenv("SLACK_APP_TOKEN")
    
    if not bot_token or not app_token:
        logger.error("请设置 SLACK_BOT_TOKEN 和 SLACK_APP_TOKEN 环境变量")
        return
    
    slack = SlackAdapter(
        bot_token=bot_token,
        app_token=app_token,
        agent_callback=agent_callback
    )
    
    manager = AdapterManager(agent_callback=agent_callback)
    manager.register_adapter(slack)
    
    try:
        logger.info("启动 Slack 适配器...")
        await manager.start_all()
        
        logger.info("Slack Bot 正在运行，按 Ctrl+C 停止")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    finally:
        await manager.stop_all()
        logger.info("Slack 适配器已停止")


async def run_wechat_adapter():
    """运行微信适配器示例"""
    from aios.adapters import WeChatAdapter, AdapterManager
    
    def qr_callback(qrcode_path):
        """二维码回调"""
        logger.info(f"请扫描二维码登录: {qrcode_path}")
    
    wechat = WeChatAdapter(
        agent_callback=agent_callback,
        qr_callback=qr_callback,
        hot_reload=True
    )
    
    manager = AdapterManager(agent_callback=agent_callback)
    manager.register_adapter(wechat)
    
    try:
        logger.info("启动微信适配器...")
        await manager.start_all()
        
        logger.info("微信 Bot 正在运行，按 Ctrl+C 停止")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    finally:
        await manager.stop_all()
        logger.info("微信适配器已停止")


async def run_dingtalk_adapter():
    """运行钉钉适配器示例"""
    from aios.adapters import DingTalkAdapter, AdapterManager
    
    webhook_url = os.getenv("DINGTALK_WEBHOOK_URL")
    secret = os.getenv("DINGTALK_SECRET")
    
    if not webhook_url or not secret:
        logger.error("请设置 DINGTALK_WEBHOOK_URL 和 DINGTALK_SECRET 环境变量")
        return
    
    dingtalk = DingTalkAdapter(
        webhook_url=webhook_url,
        secret=secret,
        agent_callback=agent_callback
    )
    
    manager = AdapterManager(agent_callback=agent_callback)
    manager.register_adapter(dingtalk)
    
    try:
        logger.info("启动钉钉适配器...")
        await manager.start_all()
        
        logger.info("钉钉 Bot 正在运行，按 Ctrl+C 停止")
        logger.info("注意：钉钉 Webhook 模式需要配合 Web 服务器使用")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    finally:
        await manager.stop_all()
        logger.info("钉钉适配器已停止")


async def run_feishu_adapter():
    """运行飞书适配器示例"""
    from aios.adapters import FeishuAdapter, AdapterManager
    
    webhook_url = os.getenv("FEISHU_WEBHOOK_URL")
    secret = os.getenv("FEISHU_SECRET")
    
    if not webhook_url or not secret:
        logger.error("请设置 FEISHU_WEBHOOK_URL 和 FEISHU_SECRET 环境变量")
        return
    
    feishu = FeishuAdapter(
        webhook_url=webhook_url,
        secret=secret,
        agent_callback=agent_callback
    )
    
    manager = AdapterManager(agent_callback=agent_callback)
    manager.register_adapter(feishu)
    
    try:
        logger.info("启动飞书适配器...")
        await manager.start_all()
        
        logger.info("飞书 Bot 正在运行，按 Ctrl+C 停止")
        logger.info("注意：飞书 Webhook 模式需要配合 Web 服务器使用")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    finally:
        await manager.stop_all()
        logger.info("飞书适配器已停止")


async def run_all_adapters():
    """同时运行所有适配器"""
    from aios.adapters import (
        TelegramAdapter,
        DiscordAdapter,
        SlackAdapter,
        AdapterManager
    )
    
    # 获取所有 Tokens
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
    discord_token = os.getenv("DISCORD_BOT_TOKEN")
    slack_bot_token = os.getenv("SLACK_BOT_TOKEN")
    slack_app_token = os.getenv("SLACK_APP_TOKEN")
    
    # 创建管理器
    manager = AdapterManager(agent_callback=agent_callback)
    
    # 注册可用的适配器
    if telegram_token:
        telegram = TelegramAdapter(
            bot_token=telegram_token,
            agent_callback=agent_callback
        )
        manager.register_adapter(telegram)
        logger.info("已注册 Telegram 适配器")
    
    if discord_token:
        discord = DiscordAdapter(
            bot_token=discord_token,
            agent_callback=agent_callback
        )
        manager.register_adapter(discord)
        logger.info("已注册 Discord 适配器")
    
    if slack_bot_token and slack_app_token:
        slack = SlackAdapter(
            bot_token=slack_bot_token,
            app_token=slack_app_token,
            agent_callback=agent_callback
        )
        manager.register_adapter(slack)
        logger.info("已注册 Slack 适配器")
    
    if not manager.list_adapters():
        logger.error("没有可用的适配器，请设置相应的环境变量")
        return
    
    try:
        # 启动所有适配器
        logger.info(f"启动 {len(manager.list_adapters())} 个适配器...")
        results = await manager.start_all()
        
        logger.info(f"启动结果: {results}")
        logger.info(f"状态: {manager.get_status()}")
        
        # 保持运行
        logger.info("所有 Bot 正在运行，按 Ctrl+C 停止")
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("收到停止信号")
    finally:
        # 停止所有适配器
        await manager.stop_all()
        logger.info("所有适配器已停止")


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法:")
        print("  python all_adapters_example.py slack      # 运行 Slack 适配器")
        print("  python all_adapters_example.py wechat     # 运行微信适配器")
        print("  python all_adapters_example.py dingtalk   # 运行钉钉适配器")
        print("  python all_adapters_example.py feishu     # 运行飞书适配器")
        print("  python all_adapters_example.py all        # 运行所有可用适配器")
        return
    
    mode = sys.argv[1]
    
    if mode == "slack":
        asyncio.run(run_slack_adapter())
    elif mode == "wechat":
        asyncio.run(run_wechat_adapter())
    elif mode == "dingtalk":
        asyncio.run(run_dingtalk_adapter())
    elif mode == "feishu":
        asyncio.run(run_feishu_adapter())
    elif mode == "all":
        asyncio.run(run_all_adapters())
    else:
        print(f"未知模式: {mode}")


if __name__ == "__main__":
    main()
