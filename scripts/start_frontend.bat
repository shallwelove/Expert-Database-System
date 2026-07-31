@echo off
chcp 65001 >nul
echo ========================================
echo  专家库系统 - 启动前端服务
echo ========================================
echo.
cd /d %~dp0\..\prototypes\frontend
echo 启动 Vite 开发服务 (http://127.0.0.1:5173)
echo.
npm run dev
pause
