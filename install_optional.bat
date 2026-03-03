@echo off
chcp 65001 >nul
echo ================================
echo 📦 安装可选依赖
echo ================================
echo.

cd /d %~dp0

echo 选择要安装的可选依赖:
echo.
echo 1. Discord 支持 (discord.py)
echo 2. 微信支持 (itchat)
echo 3. 全部安装
echo 4. 取消
echo.

set /p choice="请选择 (1-4): "

if "%choice%"=="1" (
    echo.
    echo 📦 安装 Discord 支持...
    python -m pip install discord.py
    echo.
    echo ✅ Discord 支持已安装！
) else if "%choice%"=="2" (
    echo.
    echo 📦 安装微信支持...
    python -m pip install itchat
    echo.
    echo ✅ 微信支持已安装！
    echo.
    echo ⚠️ 注意: 微信网页版 API 可能不稳定
) else if "%choice%"=="3" (
    echo.
    echo 📦 安装所有可选依赖...
    python -m pip install discord.py itchat
    echo.
    echo ✅ 所有可选依赖已安装！
) else if "%choice%"=="4" (
    echo.
    echo 👋 取消安装
    pause
    exit /b 0
) else (
    echo.
    echo ❌ 无效选择
    pause
    exit /b 1
)

echo.
echo 验证安装...
python verify_install.py

echo.
pause
