@echo off
chcp 65001 >nul
title 专家库系统 - 安装依赖
color 0B

echo.
echo ══════════════════════════════════════════════
echo.
echo        专 家 库 系 统  依 赖 安 装
echo.
echo ══════════════════════════════════════════════
echo.
echo   首次使用需要安装依赖，请稍候...
echo.
echo ══════════════════════════════════════════════
echo.

set "PROJECT_ROOT=%~dp0"
cd /d "%PROJECT_ROOT%"

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python！
    echo.
    echo 请先安装 Python 3.10 或更高版本：
    echo https://www.python.org/downloads/
    echo.
    echo 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)
echo [✓] Python 已安装

REM 检查 Node
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js！
    echo.
    echo 请先安装 Node.js 18 或更高版本：
    echo https://nodejs.org/
    echo.
    pause
    exit /b 1
)
echo [✓] Node.js 已安装

REM 安装 Python 依赖
echo.
echo [1/2] 正在安装 Python 依赖...
cd /d "%PROJECT_ROOT%prototypes\backend"
pip install fastapi uvicorn sqlalchemy pydantic
if errorlevel 1 (
    echo [错误] Python 依赖安装失败
    pause
    exit /b 1
)
echo [✓] Python 依赖安装完成

REM 安装 Node 依赖
echo.
echo [2/2] 正在安装 Node.js 依赖...
cd /d "%PROJECT_ROOT%prototypes\frontend"
call npm install
if errorlevel 1 (
    echo [错误] Node.js 依赖安装失败
    pause
    exit /b 1
)
echo [✓] Node.js 依赖安装完成

REM 创建必要目录
if not exist "%PROJECT_ROOT%backups" mkdir "%PROJECT_ROOT%backups"

echo.
echo ══════════════════════════════════════════════
echo.
echo   安装完成！
echo.
echo   现在可以双击 start.bat 启动系统
echo.
echo ══════════════════════════════════════════════
echo.
pause
