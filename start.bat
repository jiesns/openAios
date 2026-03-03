@echo off
REM AIOS v2 启动脚本 (Windows)

echo ========================================
echo AIOS v2 启动脚本
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.11+
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv\" (
    echo [提示] 未找到虚拟环境，正在创建...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
)

REM 激活虚拟环境
echo [提示] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查依赖
echo [提示] 检查依赖...
pip show pyyaml >nul 2>&1
if errorlevel 1 (
    echo [提示] 安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

REM 检查配置文件
if not exist "config.yaml" (
    echo [警告] 未找到 config.yaml，使用示例配置
    copy config.example.yaml config.yaml
)

REM 启动系统
echo.
echo ========================================
echo 启动 AIOS v2 系统
echo ========================================
echo.

python start.py

REM 退出时暂停
pause
