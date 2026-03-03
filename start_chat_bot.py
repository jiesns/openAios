#!/usr/bin/env python3
"""
AIOS v2 智能聊天机器人

完整的多平台聊天机器人，集成 LLM 和知识图谱。
"""

import asyncio
import logging
import sys
from pathlib import Path
import yaml

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from aios.chat.multi_platform_manager import MultiPlatformManager
from aios.chat.smart_agent import SmartAgent


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/chat_bot.log')
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """主函数"""
    print("=" * 70)
    print("🤖 AIOS v2 智能聊天机器人")
    print("=" * 70)
    print()
    
    # 加载配置
    config_file = Path("config/multi_platform.yaml")
    if not config_file.exists():
        config_file = Path("config/multi_platform.example.yaml")
        logger.warning(f"⚠️ 使用示例配置文件: {config_file}")
        logger.warning("⚠️ 请复制为 config/multi_platform.yaml 并修改配置")
        print()
    
    try:
        config = yaml.safe_load(config_file.read_text())
    except Exception as e:
        logger.error(f"❌ 加载配置失败: {e}")
        return
    
    # 创建目录
    Path("data/multi_platform").mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    manager = None
    agent = None
    
    try:
        # 创建代理回调
        async def agent_callback(user_id: str, content: str, platform: str) -> str:
            return await agent.process(user_id, content, platform)
        
        # 创建管理器
        manager = MultiPlatformManager(
            agent_callback=agent_callback,
            config=config,
            data_dir=Path("data/multi_platform")
        )
        
        # 创建智能代理
        llm_config = config.get('agent', {}).get('llm', {})
        agent = SmartAgent(manager, llm_config)
        
        # 启动
        await manager.start()
        
        # 显示启动信息
        print()
        print("=" * 70)
        print("✅ 系统启动成功！")
        print("=" * 70)
        print()
        
        # 显示活跃平台
        platforms = manager.get_active_platforms()
        print("📱 活跃平台:")
        for platform in platforms:
            print(f"   ✅ {platform}")
        print()
        
        # 显示 LLM 状态
        if agent.llm_client:
            provider = llm_config.get('provider', 'openai')
            model = llm_config.get('model', 'unknown')
            print(f"🤖 LLM: {provider} ({model})")
        else:
            print("⚠️ LLM 未配置（使用简单响应模式）")
        print()
        
        # 显示使用提示
        print("💡 使用提示:")
        print("   - 在 Telegram/Discord 中发送消息与 Bot 交互")
        print("   - 发送 /help 查看所有命令")
        print("   - 发送 /remind 设置提醒")
        print("   - 直接发送消息进行智能对话")
        print("   - 按 Ctrl+C 停止系统")
        print()
        print("=" * 70)
        print()
        
        # 保持运行
        while True:
            await asyncio.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 收到停止信号...")
    
    except Exception as e:
        logger.error(f"❌ 系统错误: {e}", exc_info=True)
    
    finally:
        if manager:
            await manager.stop()
        print("👋 系统已停止")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
