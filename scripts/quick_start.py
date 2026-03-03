#!/usr/bin/env python3
"""
AIOS v2 快速启动脚本

一键启动 AIOS v2 系统，自动处理配置和初始化。
"""

import sys
import asyncio
from pathlib import Path


def check_config():
    """检查配置文件"""
    config_file = Path("config.yaml")
    
    if not config_file.exists():
        print("❌ 找不到 config.yaml")
        print("\n请先创建配置文件:")
        print("  cp config.example.yaml config.yaml")
        print("  # 编辑 config.yaml 添加 API 密钥")
        return False
    
    return True


async def start_aios():
    """启动 AIOS"""
    try:
        # 导入模块
        sys.path.insert(0, "src")
        
        from aios.core import load_config
        from aios.gateway import Gateway
        from aios.monitoring import setup_logging
        
        print("🚀 启动 AIOS v2...")
        print("="*60)
        
        # 加载配置
        print("📝 加载配置...")
        config = load_config("config.yaml")
        print("✅ 配置加载成功")
        
        # 设置日志
        print("📋 设置日志...")
        setup_logging(
            log_file="./logs/aios.log",
            log_level="INFO",
            console_output=True,
            detailed=False,
            colored=True
        )
        print("✅ 日志设置完成")
        
        # 创建 Gateway
        print("🌐 创建 Gateway...")
        gateway = Gateway(config)
        print("✅ Gateway 创建成功")
        
        # 启动系统
        print("▶️  启动系统...")
        await gateway.start()
        
        print("\n" + "="*60)
        print("🎉 AIOS v2 启动成功！")
        print("="*60)
        print(f"Gateway 地址: {config.gateway.host}:{config.gateway.port}")
        print("按 Ctrl+C 停止系统")
        print("="*60 + "\n")
        
        # 保持运行
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\n\n⏹️  停止系统...")
            await gateway.stop()
            print("✅ 系统已停止")
    
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


def main():
    """主函数"""
    print("🚀 AIOS v2 快速启动")
    print("="*60 + "\n")
    
    # 检查配置
    if not check_config():
        return 1
    
    # 启动系统
    try:
        return asyncio.run(start_aios())
    except KeyboardInterrupt:
        print("\n\n👋 再见！")
        return 0


if __name__ == "__main__":
    sys.exit(main())
