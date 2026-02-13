@echo off
chcp 65001 >nul

:: Paper Acquisition Skills - 停止开发环境脚本 (Windows)

echo ==========================================
echo 停止 Paper Acquisition Skills 开发环境
echo ==========================================
echo.

cd /d "%~dp0"
cd ..

:: 检查 Docker
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Docker 未运行
    pause
    exit /b 1
)

echo 此操作将停止以下服务:
echo   [•] PostgreSQL
echo   [•] Meilisearch
echo   [•] Redis
echo.

set /p confirm="是否继续? (y/N): "
if /i not "%confirm%"=="y" (
    echo [取消] 已取消操作
    pause
    exit /b 0
)

echo.
echo [信息] 正在停止基础设施服务...
docker-compose -f docker-compose.infra.yml down

if %errorlevel% equ 0 (
    echo.
    echo ==========================================
    echo [OK] 服务已停止
    echo ==========================================
    echo.
    echo 数据卷保留:
    echo   [•] postgres_data    (PostgreSQL 数据)
    echo   [•] meilisearch_data (Meilisearch 数据)
    echo   [•] redis_data       (Redis 数据)
    echo.
    echo 如需删除数据，请运行:
    echo   docker-compose -f docker-compose.infra.yml down -v
    echo.
) else (
    echo [错误] 停止服务时出错
)

pause
