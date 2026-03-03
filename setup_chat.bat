@echo off
REM AIOS v2 多平台聊天功能安装脚本 (Windows)

echo ==================================
echo 🚀 AIOS v2 多平台聊天功能安装
echo ==================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装
    pause
    exit /b 1
)

echo ✅ Python 已安装
echo.

REM 安装基础依赖
echo 📦 安装基础依赖...
pip install pyyaml
echo.

REM 安装 Telegram 支持
set /p TELEGRAM="安装 Telegram 支持? (推荐) [Y/n]: "
if /i "%TELEGRAM%"=="n" goto skip_telegram
echo 📦 安装 Telegram 支持...
pip install python-telegram-bot
echo ✅ Telegram 支持已安装
:skip_telegram
echo.

REM 安装 Discord 支持
set /p DISCORD="安装 Discord 支持? [y/N]: "
if /i not "%DISCORD%"=="y" goto skip_discord
echo 📦 安装 Discord 支持...
pip install discord.py
echo ✅ Discord 支持已安装
:skip_discord
echo.

REM 安装微信支持
set /p WECHAT="安装微信支持? [y/N]: "
if /i not "%WECHAT%"=="y" goto skip_wechat
echo 📦 安装微信支持...
pip install itchat
echo ✅ 微信支持已安装
:skip_wechat
echo.

REM 安装 LLM 支持
set /p OPENAI="安装 OpenAI 支持? [y/N]: "
if /i not "%OPENAI%"=="y" goto skip_openai
echo 📦 安装 OpenAI 支持...
pip install openai
echo ✅ OpenAI 支持已安装
:skip_openai
echo.

REM 创建配置文件
if not exist "config\multi_platform.yaml" (
    echo 📝 创建配置文件...
    copy config\multi_platform.example.yaml config\multi_platform.yaml
    echo ✅ 配置文件已创建: config\multi_platform.yaml
    echo ⚠️ 请编辑配置文件，填入你的 Bot Token
) else (
    echo ✅ 配置文件已存在
)
echo.

REM 创建目录
if not exist "data\multi_platform" mkdir data\multi_platform
if not exist "logs" mkdir logs
echo ✅ 目录已创建
echo.

echo ==================================
echo 🎉 安装完成！
echo ==================================
echo.
echo 📚 下一步:
echo    1. 编辑配置文件: config\multi_platform.yaml
echo    2. 填入你的 Bot Token
echo    3. 启动系统: python start_chat_bot.py
echo.
echo 💡 获取 Telegram Bot Token:
echo    1. 在 Telegram 搜索 @BotFather
echo    2. 发送 /newbot 创建 bot
echo    3. 按提示操作获取 token
echo.
echo 📖 查看文档: 多平台聊天使用指南.md
echo.

pause
