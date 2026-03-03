"""
WhatsApp 适配器使用示例

演示如何使用 WhatsApp 适配器创建聊天机器人。
"""

import asyncio
import logging
from pathlib import Path
import sys

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.aios.adapters import WhatsAppAdapter, AdapterMessage

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def handle_message(message: AdapterMessage):
    """
    处理接收到的消息
    
    Args:
        message: 适配器消息
    """
    logger.info(f"收到消息: {message.user_id} - {message.content}")
    
    # 简单的回复逻辑
    content = message.content.lower()
    
    if content == "你好" or content == "hi" or content == "hello":
        response = "你好！我是 AIOS 助手，很高兴为你服务！\n\n可用命令：\n- 帮助 - 查看帮助\n- 状态 - 查看系统状态\n- 图片 - 发送测试图片"
    
    elif content == "帮助" or content == "help":
        response = """
📖 AIOS WhatsApp 助手帮助

可用命令：
• 你好 - 打招呼
• 帮助 - 显示此帮助
• 状态 - 查看系统状态
• 图片 - 发送测试图片
• 文档 - 发送测试文档

直接发送消息即可与 AI 对话。
"""
    
    elif content == "状态" or content == "status":
        response = "✅ 系统运行正常\n⏰ 时间: " + str(asyncio.get_event_loop().time())
    
    elif content == "图片" or content == "image":
        # 发送图片示例
        # 注意：需要先准备一张测试图片
        try:
            await adapter.send_image(
                user_id=message.user_id,
                image_path="test_image.jpg",
                caption="这是一张测试图片"
            )
            return  # 已发送图片，不需要文本回复
        except Exception as e:
            response = f"发送图片失败: {e}"
    
    elif content == "文档" or content == "document":
        # 发送文档示例
        try:
            await adapter.send_document(
                user_id=message.user_id,
                document_path="test_document.pdf",
                caption="这是一个测试文档"
            )
            return
        except Exception as e:
            response = f"发送文档失败: {e}"
    
    else:
        # 回显消息
        response = f"你说：{message.content}\n\n发送 '帮助' 查看可用命令。"
    
    # 发送回复
    try:
        await adapter.send_message(message.user_id, response)
    except Exception as e:
        logger.error(f"发送消息失败: {e}")


async def main():
    """主函数"""
    global adapter
    
    # 配置（从环境变量或配置文件读取）
    import os
    
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "YOUR_PHONE_NUMBER_ID")
    access_token = os.getenv("WHATSAPP_ACCESS_TOKEN", "YOUR_ACCESS_TOKEN")
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "YOUR_VERIFY_TOKEN")
    webhook_url = os.getenv("WHATSAPP_WEBHOOK_URL", "https://your-domain.com/webhook")
    
    # 检查配置
    if phone_number_id == "YOUR_PHONE_NUMBER_ID":
        logger.error("请配置 WhatsApp API 凭证！")
        logger.info("设置环境变量：")
        logger.info("  WHATSAPP_PHONE_NUMBER_ID")
        logger.info("  WHATSAPP_ACCESS_TOKEN")
        logger.info("  WHATSAPP_VERIFY_TOKEN")
        logger.info("  WHATSAPP_WEBHOOK_URL")
        return
    
    # 创建适配器
    adapter = WhatsAppAdapter(
        phone_number_id=phone_number_id,
        access_token=access_token,
        verify_token=verify_token,
        agent_callback=handle_message,
        webhook_url=webhook_url,
        # 可选：配置白名单
        # allowed_numbers=["+8613800138000"]
    )
    
    # 启动适配器
    logger.info("正在启动 WhatsApp 适配器...")
    await adapter.start()
    
    logger.info("WhatsApp Bot 已启动！")
    logger.info(f"Webhook URL: {webhook_url}")
    logger.info("请在 Facebook Developers 控制台配置 Webhook")
    logger.info("\n按 Ctrl+C 停止")
    
    # 保持运行
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("\n正在停止...")
        await adapter.stop()
        logger.info("已停止")


if __name__ == "__main__":
    # 运行
    asyncio.run(main())
