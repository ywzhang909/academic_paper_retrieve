@echo off
chcp 65001 >nul

:: Paper Acquisition Skills - 服务状态检查脚本 (Windows)

cd /d "%~dp0"
cd ..

echo ==========================================
echo Paper Acquisition Skills - 服务状态
echo ==========================================
echo.

:: 检查 Docker
echo [Docker 状态]
docker info >nul 2>&1
if %errorlevel% equ 0 (
    echo   [OK] Docker 运行正常
) else (
    echo   [错误] Docker 未运行
    pause
    exit /b 1
)
echo.

:: 检查基础设施服务
echo [基础设施服务]

:: PostgreSQL
docker ps | findstr "pas-postgres" >nul 2>&1
if %errorlevel% equ 0 (
    docker exec pas-postgres pg_isready -U pas >nul 2>&1
    if %errorlevel% equ 0 (
        echo   [运行中] PostgreSQL   (端口: 5432)
    ) else (
        echo   [启动中] PostgreSQL   (端口: 5432)
    )
) else (
    echo   [停止] PostgreSQL   (端口: 5432)
)

:: Meilisearch
docker ps | findstr "pas-meilisearch" >nul 2>&1
if %errorlevel% equ 0 (
    curl -s http://localhost:7700/health >nul 2>&1
    if %errorlevel% equ 0 (
        echo   [运行中] Meilisearch  (端口: 7700)
    ) else (
        echo   [启动中] Meilisearch  (端口: 7700)
    )
) else (
    echo   [停止] Meilisearch  (端口: 7700)
)

:: Redis
docker ps | findstr "pas-redis" >nul 2>&1
if %errorlevel% equ 0 (
    docker exec pas-redis redis-cli ping >nul 2>&1
    if %errorlevel% equ 0 (
        echo   [运行中] Redis        (端口: 6379)
    ) else (
        echo   [启动中] Redis        (端口: 6379)
    )
) else (
    echo   [停止] Redis        (端口: 6379)
)

echo.

:: 检查本地服务
echo [本地开发服务]

:: 后端
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo   [运行中] 后端 API     (端口: 8000)
) else (
    echo   [停止] 后端 API     (端口: 8000)
    echo   提示: call .venv\Scripts\activate ^&^& uvicorn paper_acquisition_skills.main:app --reload
)

:: 前端
curl -s http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo   [运行中] 前端界面   (端口: 3000)
) else (
    echo   [停止] 前端界面   (端口: 3000)
    echo   提示: cd frontend ^&^& npm run dev
)

echo.

:: 检查虚拟环境
echo [Python 环境]
if exist .venv (
    echo   [OK] 虚拟环境已创建
) else (
    echo   [未创建] 虚拟环境
    echo   提示: uv venv
)

echo.

:: 检查前端依赖
echo [前端环境]
if exist frontend\node_modules (
    echo   [OK] 前端依赖已安装
) else (
    echo   [未安装] 前端依赖
    echo   提示: cd frontend ^&^& npm install
)

echo.
echo ==========================================
echo.
echo 快速操作:
echo   scripts\dev-start.bat    启动基础设施
echo   scripts\dev-stop.bat     停止基础设施
echo   scripts\dev-logs.bat     查看日志
echo.

pause
