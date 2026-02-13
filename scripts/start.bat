@echo off
chcp 65001 >nul
echo ==========================================
echo Paper Acquisition Skills - 快速启动
echo ==========================================
echo.

:: 检查 .env 文件
if not exist .env (
    echo 创建环境配置文件...
    copy .env.example .env
    echo 请编辑 .env 文件配置您的数据库和 API 密钥
echo.
)

:: 启动基础设施
echo 启动基础设施服务 (PostgreSQL, Meilisearch, Redis)...
docker-compose up -d postgres meilisearch redis

if %errorlevel% neq 0 (
    echo 错误: Docker 服务启动失败
    echo 请确保 Docker 已安装并运行
    exit /b 1
)

echo.
echo 等待服务启动...
timeout /t 5 /nobreak >nul

:: 检查虚拟环境
if not exist .venv (
    echo 创建 Python 虚拟环境...
    uv venv
)

:: 激活虚拟环境并运行迁移
echo 运行数据库迁移...
call .venv\Scripts\activate

:: 检查 alembic 是否安装
alembic --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 安装依赖...
    uv pip install -e ".[dev]"
)

alembic upgrade head
if %errorlevel% neq 0 (
    echo 警告: 数据库迁移失败
)

echo.
echo ==========================================
echo 启动完成!
echo ==========================================
echo.
echo 服务地址:
echo   - 前端: http://localhost:3000
echo   - 后端 API: http://localhost:8000
echo   - API 文档: http://localhost:8000/docs
echo   - PostgreSQL: localhost:5432
echo   - Meilisearch: localhost:7700
echo   - Redis: localhost:6379
echo.
echo 命令提示:
echo   - 启动后端: uvicorn paper_acquisition_skills.main:app --reload
echo   - 启动前端: cd frontend ^&^& npm run dev
echo   - 查看日志: docker-compose logs -f
echo   - 停止服务: docker-compose down
echo.

:: 询问是否启动开发服务器
set /p START_DEV=是否启动开发服务器? (y/n): 
if /i "%START_DEV%"=="y" (
    start cmd /k "call .venv\Scripts\activate && uvicorn paper_acquisition_skills.main:app --reload"
    cd frontend
    start cmd /k "npm run dev"
    cd ..
)

echo.
echo 完成!
