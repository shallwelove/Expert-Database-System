@echo off
chcp 65001 >nul
echo ========================================
echo  专家库系统 - 启动后端服务
echo ========================================
echo.
cd /d %~dp0\..\prototypes\backend
echo 启动 FastAPI 服务 (http://127.0.0.1:8765)
echo.
uvicorn main:app --host 127.0.0.1 --port 8765
pause
