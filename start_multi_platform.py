#!/usr/bin/env python3
"""
多平台聊天系统启动脚本

启动 AIOS v2 多平台聊天功能，包括：
- Telegram Bot
- Discord Bot
- 微信 Bot
- HTTP API
- 主动提醒系统
"""

import asyncio
import logging
import sys
from pathlib import Path
import yaml
from datetime import datetime, timedelta

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from aios.chat.multi_platform_manager import MultiPlatformManager


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/multi_platform.log')
    ]
)

logger = logging.getLogger(__name__)


class SimpleAgent:
    """简单的代理实现（示例）"""
    
    def __init__(self, manager: MultiPlatformManager):
        self.manager = manager
    
    async def process(self, user_id: str, content: str, platform: str) -> str:
        """
        处理用户消息
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            platform: 平台名称
            
        Returns:
            响应内容
        """
        logger.info(f"📨 处理消息 [{platform}:{user_id}]: {content}")
        
        # 处理命令
        if content.startswith('/'):
            return await self._handle_command(user_id, content, platform)
        
        # 处理普通消息
        return await self._handle_message(user_id, content, platform)
    
    async def _handle_command(self, user_id: str, content: str, platform: str) -> str:
        """处理命令"""
        parts = content.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        if command == '/start' or command == '/help':
            return self._get_help_message()
        
        elif command == '/remind':
            return await self._handle_remind(user_id, platform, args)
        
        elif command == '/list_reminders':
            return self._handle_list_reminders(user_id, platform)
        
        elif command == '/cancel_reminder':
            return self._handle_cancel_reminder(args)
        
        elif command == '/status':
            return self._handle_status()
        
        else:
            return f"未知命令: {command}\n\n使用 /help 查看可用命令"
    
    def _get_help_message(self) -> str:
        """获取帮助消息"""
        return """
🤖 AIOS v2 智能助手

📋 可用命令：

/help - 显示此帮助信息
/remind <时间> <内容> - 设置提醒
  示例：/remind 10分钟后 开会
  示例：/remind 明天9点 晨会
/list_reminders - 查看我的提醒
/cancel_reminder <ID> - 取消提醒
/status - 查看系统状态

💬 直接发送消息即可与我对话！

🎯 我可以帮你：
- 管理项目和任务
- 组织知识和文档
- 设置提醒和通知
- 回答问题和提供建议
        """.strip()
    
    async def _handle_remind(self, user_id: str, platform: str, args: str) -> str:
        """处理提醒命令"""
        if not args:
            return "请指定提醒时间和内容\n示例：/remind 10分钟后 开会"
        
        try:
            # 简单的时间解析（实际应用中应该更复杂）
            trigger_time = self._parse_time(args)
            message = args.split(maxsplit=1)[1] if ' ' in args else args
            
            reminder_id = self.manager.add_reminder(
                user_id=user_id,
                platform=platform,
                title="提醒",
                message=message,
                trigger_time=trigger_time
            )
            
            return f"✅ 提醒已设置！\n\n时间：{trigger_time.strftime('%Y-%m-%d %H:%M')}\n内容：{message}\nID：{reminder_id[:8]}"
            
        except Exception as e:
            logger.error(f"设置提醒失败: {e}")
            return f"❌ 设置提醒失败: {e}"
    
    def _parse_time(self, text: str) -> datetime:
        """解析时间（简单实现）"""
        now = datetime.now()
        
        if '分钟后' in text:
            minutes = int(text.split('分钟后')[0].strip())
            return now + timedelta(minutes=minutes)
        elif '小时后' in text:
            hours = int(text.split('小时后')[0].strip())
            return now + timedelta(hours=hours)
        elif '明天' in text:
            return now + timedelta(days=1)
        else:
            # 默认 10 分钟后
            return now + timedelta(minutes=10)
    
    def _handle_list_reminders(self, user_id: str, platform: str) -> str:
        """列出提醒"""
        reminders = self.manager.get_user_reminders(user_id, platform)
        
        if not reminders:
            return "📋 你还没有设置任何提醒"
        
        lines = ["📋 你的提醒：\n"]
        for r in reminders:
            lines.append(f"• {r.title}: {r.message}")
            lines.append(f"  时间：{r.trigger_time.strftime('%Y-%m-%d %H:%M')}")
            lines.append(f"  ID：{r.id[:8]}\n")
        
        return "\n".join(lines)
    
    def _handle_cancel_reminder(self, reminder_id: str) -> str:
        """取消提醒"""
        if not reminder_id:
            return "请指定提醒 ID\n示例：/cancel_reminder abc123"
        
        # 查找完整 ID
        all_reminders = self.manager.reminder_system.list_reminders()
        full_id = None
        for r in all_reminders:
            if r.id.startswith(reminder_id):
                full_id = r.id
                break
        
        if not full_id:
            return f"❌ 未找到 ID 为 {reminder_id} 的提醒"
        
        if self.manager.remove_reminder(full_id):
            return f"✅ 提醒已取消"
        else:
            return f"❌ 取消提醒失败"
    
    def _handle_status(self) -> str:
        """查看状态"""
        platforms = self.manager.get_active_platforms()
        total_reminders = len(self.manager.reminder_system.list_reminders())
        
        return f"""
📊 系统状态

🌐 活跃平台：{', '.join(platforms)}
🔔 活跃提醒：{total_reminders} 个
✅ 系统运行正常
        """.strip()
    
    async def _handle_message(self, user_id: str, content: str, platform: str) -> str:
        """处理普通消息"""
        # 这里可以集成 LLM 进行智能对话
        # 目前返回简单响应
        
        responses = [
            f"收到你的消息：{content}",
            "我是 AIOS v2 智能助手，很高兴为你服务！",
            "使用 /help 查看我能做什么。"
        ]
        
        return "\n\n".join(responses)


async def main():
    """主函数"""
    logger.info("=" * 70)
    logger.info("🚀 AIOS v2 多平台聊天系统")
    logger.info("=" * 70)
    
    # 加载配置
    config_file = Path("config/multi_platform.yaml")
    if not config_file.exists():
        config_file = Path("config/multi_platform.example.yaml")
        logger.warning(f"⚠️ 使用示例配置文件: {config_file}")
        logger.warning("⚠️ 请复制为 config/multi_platform.yaml 并修改配置")
    
    try:
        config = yaml.safe_load(config_file.read_text())
    except Exception as e:
        logger.error(f"❌ 加载配置失败: {e}")
        return
    
    # 创建数据目录
    data_dir = Path("data/multi_platform")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建日志目录
    Path("logs").mkdir(exist_ok=True)
    
    # 创建管理器
    manager = None
    
    try:
        # 创建代理回调
        async def agent_callback(user_id: str, content: str, platform: str) -> str:
            return await agent.process(user_id, content, platform)
        
        # 创建管理器
        manager = MultiPlatformManager(
            agent_callback=agent_callback,
            config=config,
            data_dir=data_dir
        )
        
        # 创建代理
        agent = SimpleAgent(manager)
        
        # 启动
        await manager.start()
        
        logger.info("")
        logger.info("=" * 70)
        logger.info("✅ 系统启动成功！")
        logger.info("=" * 70)
        logger.info("")
        logger.info("📱 活跃平台:")
        for platform in manager.get_active_platforms():
            logger.info(f"   ✅ {platform}")
        logger.info("")
        logger.info("💡 提示:")
        logger.info("   - 在 Telegram/Discord 中发送消息与 Bot 交互")
        logger.info("   - 使用 /help 查看可用命令")
        logger.info("   - 使用 /remind 设置提醒")
        logger.info("   - 按 Ctrl+C 停止系统")
        logger.info("")
        logger.info("=" * 70)
        
        # 保持运行
        while True:
            await asyncio.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("\n\n🛑 收到停止信号...")
    
    except Exception as e:
        logger.error(f"❌ 系统错误: {e}", exc_info=True)
    
    finally:
        if manager:
            await manager.stop()
        logger.info("👋 系统已停止")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
