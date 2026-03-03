# AIOS v2 启动脚本 (PowerShell)

Write-Host "================================" -ForegroundColor Cyan
Write-Host "🚀 AIOS v2 启动脚本" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# 切换到脚本目录
Set-Location $PSScriptRoot

# 检查 Python
Write-Host "📋 检查 Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python 未安装或未添加到 PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "请先安装 Python: https://www.python.org/downloads/" -ForegroundColor Yellow
    pause
    exit 1
}
Write-Host ""

# 验证依赖
Write-Host "📦 验证依赖..." -ForegroundColor Yellow
python verify_install.py
Write-Host ""

# 选择启动模式
Write-Host "================================" -ForegroundColor Cyan
Write-Host "选择启动模式:" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host "1. 启动主系统 (HTTP API + 知识图谱)"
Write-Host "2. 启动聊天机器人"
Write-Host "3. 启动所有服务"
Write-Host "4. 退出"
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$choice = Read-Host "请选择 (1-4)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🚀 启动主系统..." -ForegroundColor Green
        python start.py
    }
    "2" {
        Write-Host ""
        Write-Host "🤖 启动聊天机器人..." -ForegroundColor Green
        python start_chat_bot.py
    }
    "3" {
        Write-Host ""
        Write-Host "🚀 启动所有服务..." -ForegroundColor Green
        Write-Host ""
        
        # 启动主系统
        Write-Host "启动主系统..." -ForegroundColor Yellow
        Start-Process -FilePath "python" -ArgumentList "start.py" -WindowStyle Normal
        Start-Sleep -Seconds 5
        
        # 启动聊天机器人
        Write-Host "启动聊天机器人..." -ForegroundColor Yellow
        Start-Process -FilePath "python" -ArgumentList "start_chat_bot.py" -WindowStyle Normal
        
        Write-Host ""
        Write-Host "✅ 所有服务已启动！" -ForegroundColor Green
        Write-Host ""
        Write-Host "访问:" -ForegroundColor Cyan
        Write-Host "  - 主 API: http://localhost:18080/docs"
        Write-Host "  - 知识图谱: http://localhost:8000"
        Write-Host ""
        Write-Host "按任意键关闭此窗口..." -ForegroundColor Yellow
        pause
    }
    "4" {
        Write-Host ""
        Write-Host "👋 再见！" -ForegroundColor Green
        exit 0
    }
    default {
        Write-Host ""
        Write-Host "❌ 无效选择" -ForegroundColor Red
        pause
        exit 1
    }
}
