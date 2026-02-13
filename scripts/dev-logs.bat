@echo off
chcp 65001 >nul

:: Paper Acquisition Skills - 查看日志脚本 (Windows)

cd /d "%~dp0"
cd ..

:: 显示菜单
echo ==========================================
echo Paper Acquisition Skills - 服务日志
echo ==========================================
echo.
echo 请选择服务:
echo   1) PostgreSQL
echo   2) Meilisearch
echo   3) Redis
echo   4) 所有服务
echo   5) 退出
echo.

set /p choice="请输入选项 (1-5): "

if "%choice%"=="1" set SERVICE=postgres
if "%choice%"=="2" set SERVICE=meilisearch
if "%choice%"=="3" set SERVICE=redis
if "%choice%"=="4" set SERVICE=all
if "%choice%"=="5" exit /b 0

if "%SERVICE%"=="" (
    echo 无效选项
    pause
    exit /b 1
)

echo.
echo [信息] 查看日志 (按 Ctrl+C 退出)...
echo.

if "%SERVICE%"=="all" (
    docker-compose -f docker-compose.infra.yml logs -f
) else (
    docker-compose -f docker-compose.infra.yml logs -f %SERVICE%
)

pause
