@echo off
chcp 65001 >nul
echo ========================================
echo  专家库系统 - 数据库备份
echo ========================================
echo.

set BACKUP_DIR=%~dp0\..\backups
if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

set TIMESTAMP=%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%
set TIMESTAMP=%TIMESTAMP: =0%

copy "%~dp0\..\prototypes\backend\expert_db.sqlite" "%BACKUP_DIR%\expert_db_%TIMESTAMP%.sqlite"

echo.
echo 备份完成: backups\expert_db_%TIMESTAMP%.sqlite
echo.
pause
