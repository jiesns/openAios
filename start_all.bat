@echo off
chcp 65001 >nul
echo ================================
echo 🚀 AIOS v2 启动脚本
echo ================================
echo.

cd /d %~dp0

echo 📋 检查 Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装或未添加到 PATH
    echo.
    echo 请先安装 Python: https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo.

echo 📦 验证依赖...
python verify_install.py
if errorlevel 1 (
    echo.
    echo ⚠️ 部分依赖未安装
    echo.
    set /p install="是否现在安装? (Y/n): "
    if /i "%install%"=="Y" (
        echo.
        echo 安装依赖...
        python -m pip install pyyaml fastapi uvicorn sqlalchemy chromadb python-telegram-bot
    )
)
echo.

echo ================================
echo 选择启动模式:
echo ================================
echo 1. 启动主系统 (HTTP API + 知识图谱)
echo 2. 启动聊天机器人
echo 3. 启动所有服务
echo 4. 退出
echo ================================
echo.

set /p choice="请选择 (1-4): "

if "%choice%"=="1" (
    echo.
    echo 🚀 启动主系统...
    python start.py
) else if "%choice%"=="2" (
    echo.
    echo 🤖 启动聊天机器人...
    python start_chat_bot.py
) else if "%choice%"=="3" (
    echo.
    echo 🚀 启动所有服务...
    echo.
    echo 启动主系统...
    start "AIOS v2 - Main System" python start.py
    timeout /t 5 /nobreak >nul
    echo.
    echo 启动聊天机器人...
    start "AIOS v2 - Chat Bot" python start_chat_bot.py
    echo.
    echo ✅ 所有服务已启动！
    echo.
    echo 访问:
    echo   - 主 API: http://localhost:18080/docs
    echo   - 知识图谱: http://localhost:8000
    echo.
    echo 按任意键关闭此窗口...
    pause >nul
) else if "%choice%"=="4" (
    echo.
    echo 👋 再见！
    exit /b 0
) else (
    echo.
    echo ❌ 无效选择
    pause
    exit /b 1
)
