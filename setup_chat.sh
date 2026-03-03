#!/bin/bash
# AIOS v2 多平台聊天功能安装脚本

echo "=================================="
echo "🚀 AIOS v2 多平台聊天功能安装"
echo "=================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 未安装"
    exit 1
fi

echo "✅ Python 版本: $(python3 --version)"
echo ""

# 安装基础依赖
echo "📦 安装基础依赖..."
pip install pyyaml
echo ""

# 询问安装 Telegram 支持
read -p "安装 Telegram 支持? (推荐) [Y/n] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]] || [[ -z $REPLY ]]; then
    echo "📦 安装 Telegram 支持..."
    pip install python-telegram-bot
    echo "✅ Telegram 支持已安装"
fi
echo ""

# 询问安装 Discord 支持
read -p "安装 Discord 支持? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 安装 Discord 支持..."
    pip install discord.py
    echo "✅ Discord 支持已安装"
fi
echo ""

# 询问安装微信支持
read -p "安装微信支持? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 安装微信支持..."
    pip install itchat
    echo "✅ 微信支持已安装"
fi
echo ""

# 询问安装 LLM 支持
read -p "安装 OpenAI 支持? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 安装 OpenAI 支持..."
    pip install openai
    echo "✅ OpenAI 支持已安装"
fi
echo ""

# 创建配置文件
if [ ! -f "config/multi_platform.yaml" ]; then
    echo "📝 创建配置文件..."
    cp config/multi_platform.example.yaml config/multi_platform.yaml
    echo "✅ 配置文件已创建: config/multi_platform.yaml"
    echo "⚠️ 请编辑配置文件，填入你的 Bot Token"
else
    echo "✅ 配置文件已存在"
fi
echo ""

# 创建目录
mkdir -p data/multi_platform
mkdir -p logs
echo "✅ 目录已创建"
echo ""

echo "=================================="
echo "🎉 安装完成！"
echo "=================================="
echo ""
echo "📚 下一步:"
echo "   1. 编辑配置文件: config/multi_platform.yaml"
echo "   2. 填入你的 Bot Token"
echo "   3. 启动系统: python start_chat_bot.py"
echo ""
echo "💡 获取 Telegram Bot Token:"
echo "   1. 在 Telegram 搜索 @BotFather"
echo "   2. 发送 /newbot 创建 bot"
echo "   3. 按提示操作获取 token"
echo ""
echo "📖 查看文档: 多平台聊天使用指南.md"
echo ""
