#!/usr/bin/env python3
"""
验证 AIOS v2 安装
"""
import sys

def check_module(module_name, display_name=None):
    """检查模块是否已安装"""
    if display_name is None:
        display_name = module_name
    
    try:
        __import__(module_name)
        print(f"✅ {display_name} 已安装")
        return True
    except ImportError:
        print(f"❌ {display_name} 未安装")
        return False

def main():
    print("=" * 50)
    print("🔍 AIOS v2 安装验证")
    print("=" * 50)
    print()
    
    # 检查 Python 版本
    print(f"Python 版本: {sys.version}")
    print()
    
    # 基础依赖
    print("📦 基础依赖:")
    basic_deps = [
        ("yaml", "pyyaml"),
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("sqlalchemy", "sqlalchemy"),
        ("chromadb", "chromadb"),
    ]
    
    basic_ok = all(check_module(mod, name) for mod, name in basic_deps)
    print()
    
    # 聊天功能依赖
    print("💬 聊天功能依赖:")
    chat_deps = [
        ("telegram", "python-telegram-bot"),
    ]
    
    chat_ok = all(check_module(mod, name) for mod, name in chat_deps)
    print()
    
    # 可选依赖
    print("⚠️ 可选依赖:")
    optional_deps = [
        ("discord", "discord.py"),
        ("itchat", "itchat (微信)"),
        ("openai", "openai"),
        ("anthropic", "anthropic"),
    ]
    
    for mod, name in optional_deps:
        check_module(mod, name)
    print()
    
    # 总结
    print("=" * 50)
    if basic_ok and chat_ok:
        print("🎉 所有必需依赖已安装！")
        print()
        print("下一步:")
        print("1. 配置系统: 编辑 config.yaml")
        print("2. 启动主系统: python start.py")
        print("3. 启动聊天机器人: python start_chat_bot.py")
    else:
        print("⚠️ 部分依赖未安装")
        print()
        print("安装缺失的依赖:")
        if not basic_ok:
            print("  python -m pip install pyyaml fastapi uvicorn sqlalchemy chromadb")
        if not chat_ok:
            print("  python -m pip install python-telegram-bot")
    print("=" * 50)

if __name__ == "__main__":
    main()
