@echo off
chcp 65001 >nul
title 专家库系统 - 停止服务

echo.
echo 正在停止专家库系统服务...
echo.

REM 停止 uvicorn (Python 后端)
taskkill /F /IM python.exe /FI "WINDOWTITLE eq 专家库系统 - 后端*" >nul 2>&1
taskkill /F /IM uvicorn.exe >nul 2>&1

REM 停止 node (前端)
taskkill /F /IM node.exe /FI "WINDOWTITLE eq 专家库系统 - 前端*" >nul 2>&1

echo 服务已停止。
echo.
timeout /t 2 /nobreak >nul
