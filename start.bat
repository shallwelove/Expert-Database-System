@echo off
chcp 65001 >nul
title 专家库系统 - 启动
color 0A

echo.
echo ══════════════════════════════════════════════
echo.
echo        专 家 库 系 统  启 动 向 导
echo.
echo ══════════════════════════════════════════════
echo.
echo   正在启动服务，请稍候...
echo.
echo   （首次启动可能需要 10-20 秒）
echo.
echo ══════════════════════════════════════════════
echo.

REM 获取脚本所在目录的绝对路径
set "PROJECT_ROOT=%~dp0"
cd /d "%PROJECT_ROOT%"

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查 Node
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js 18+
    echo 下载地址: https://nodejs.org/
    pause
    exit /b 1
)

REM 启动后端
echo [1/2] 正在启动后端服务...
start "专家库系统 - 后端" cmd /c "cd /d "%PROJECT_ROOT%prototypes\backend" && uvicorn main:app --host 0.0.0.0 --port 8765"
timeout /t 3 /nobreak >nul

REM 启动前端
echo [2/2] 正在启动前端服务...
start "专家库系统 - 前端" cmd /c "cd /d "%PROJECT_ROOT%prototypes\frontend" && npm run dev"
timeout /t 5 /nobreak >nul

echo.
echo ══════════════════════════════════════════════
echo.
echo   启动完成！请在浏览器中访问：
echo.
echo   >>>  http://127.0.0.1:5173  <<<
echo.
echo   （如未自动打开，请手动输入地址）
echo.
echo ══════════════════════════════════════════════
echo.
echo   提示：
echo   - 关闭此窗口不会停止服务
echo   - 如需停止，请关闭"后端"和"前端"窗口
echo.
echo ══════════════════════════════════════════════
echo.

REM 自动打开浏览器
start http://127.0.0.1:5173

echo 按任意键退出此向导（服务将继续运行）...
pause >nul
