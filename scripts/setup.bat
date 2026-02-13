# Paper Acquisition Skills - 快速启动脚本

@echo off
chcp 65001 >nul
echo ==========================================
echo Paper Acquisition Skills - 安装部署脚本
echo ==========================================
echo.

:: 检查 uv
where uv >nul 2>nul
if %errorlevel% neq 0 (
    echo [1/6] 正在安装 uv...
    powershell -Command "Invoke-WebRequest -Uri https://astral.sh/uv/install.ps1 -UseBasicParsing | Invoke-Expression"
    if %errorlevel% neq 0 (
        echo 错误: uv 安装失败
        exit /b 1
    )
) else (
    echo [1/6] uv 已安装
)

:: 创建虚拟环境并安装依赖
echo [2/6] 创建 Python 虚拟环境并安装依赖...
uv venv
if %errorlevel% neq 0 (
    echo 错误: 虚拟环境创建失败
    exit /b 1
)

uv pip install -e ".[dev]"
if %errorlevel% neq 0 (
    echo 错误: Python 依赖安装失败
    exit /b 1
)

:: 配置 npm 国内源
echo [3/6] 配置 npm 国内源...
cd frontend

:: 检查 Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: Node.js 未安装，请先安装 Node.js 20+
    cd ..
    exit /b 1
)

:: 配置 npm 国内源
npm config set registry https://registry.npmmirror.com
echo npm 源已设置为: https://registry.npmmirror.com

:: 安装前端依赖
echo [4/6] 安装前端依赖...
npm install
if %errorlevel% neq 0 (
    echo 错误: 前端依赖安装失败
    cd ..
    exit /b 1
)

cd ..

:: 创建环境文件
echo [5/6] 创建环境配置文件...
if not exist .env (
    copy .env.example .env
    echo 已创建 .env 文件，请编辑配置您的数据库和 API 密钥
)

:: 创建上传目录
echo [6/6] 创建上传目录...
if not exist uploads mkdir uploads

:: 启动 Docker 服务
echo.
echo ==========================================
echo 启动基础设施服务 (PostgreSQL, Meilisearch, Redis)...
echo ==========================================
docker-compose up -d postgres meilisearch redis

if %errorlevel% neq 0 (
    echo 警告: Docker 服务启动失败，请确保 Docker 已安装并运行
    echo 您可以稍后手动运行: docker-compose up -d postgres meilisearch redis
)

echo.
echo ==========================================
echo 安装完成！
echo ==========================================
echo.
echo 使用方法:
echo   1. 启动后端: uvicorn paper_acquisition_skills.main:app --reload
echo   2. 启动前端: cd frontend ^&^& npm run dev
echo   3. 访问: http://localhost:3000
echo.
echo 数据库迁移:
echo   alembic upgrade head
echo.
