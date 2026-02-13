#!/bin/bash

# Paper Acquisition Skills - 本地开发环境启动脚本
# 依赖服务使用 Docker，前后端在本地运行

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}Paper Acquisition Skills - 本地开发环境${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查 Docker
echo -e "${YELLOW}[1/7] 检查 Docker 状态...${NC}"
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker 未安装${NC}"
    echo "请先安装 Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! docker info &> /dev/null; then
    echo -e "${RED}错误: Docker 未运行${NC}"
    echo "请启动 Docker Desktop 或 Docker 服务"
    exit 1
fi

echo -e "${GREEN}✓ Docker 运行正常${NC}"

# 创建 .env 文件
echo -e "${YELLOW}[2/7] 检查环境配置...${NC}"
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ 已创建 .env 文件（从 .env.example 复制）${NC}"
    else
        echo -e "${RED}错误: 找不到 .env.example 文件${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ .env 文件已存在${NC}"
fi

# 启动基础设施服务
echo -e "${YELLOW}[3/7] 启动基础设施服务...${NC}"
echo "正在启动 PostgreSQL, Meilisearch, Redis..."

docker-compose -f docker-compose.infra.yml up -d

if [ $? -ne 0 ]; then
    echo -e "${RED}错误: 基础设施服务启动失败${NC}"
    exit 1
fi

# 等待服务健康检查
echo -e "${YELLOW}[4/7] 等待服务就绪...${NC}"
echo "等待 PostgreSQL..."
until docker exec pas-postgres pg_isready -U pas > /dev/null 2>&1; do
    sleep 1
done
echo -e "${GREEN}✓ PostgreSQL 就绪${NC}"

echo "等待 Meilisearch..."
until curl -s http://localhost:7700/health > /dev/null 2>&1; do
    sleep 1
done
echo -e "${GREEN}✓ Meilisearch 就绪${NC}"

echo "等待 Redis..."
until docker exec pas-redis redis-cli ping > /dev/null 2>&1; do
    sleep 1
done
echo -e "${GREEN}✓ Redis 就绪${NC}"

# 检查 uv
echo -e "${YELLOW}[5/7] 检查 Python 环境...${NC}"
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}安装 uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

# 创建虚拟环境并安装依赖
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    uv venv
fi

# 激活虚拟环境并安装依赖
echo -e "${YELLOW}安装/更新 Python 依赖...${NC}"
source .venv/bin/activate 2>/dev/null || . .venv/Scripts/activate

# 检查是否需要安装依赖
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}安装依赖包（首次需要几分钟）...${NC}"
    uv pip install -e ".[dev]"
fi

echo -e "${GREEN}✓ Python 环境就绪${NC}"

# 运行数据库迁移
echo -e "${YELLOW}[6/7] 运行数据库迁移...${NC}"
if alembic upgrade head; then
    echo -e "${GREEN}✓ 数据库迁移完成${NC}"
else
    echo -e "${RED}✗ 数据库迁移失败${NC}"
    echo "请检查数据库连接配置"
fi

# 检查前端环境
echo -e "${YELLOW}[7/7] 检查前端环境...${NC}"
cd frontend

if ! command -v node &> /dev/null; then
    echo -e "${RED}错误: Node.js 未安装${NC}"
    echo "请先安装 Node.js 20+: https://nodejs.org/"
    cd ..
    exit 1
fi

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}安装前端依赖（首次需要几分钟）...${NC}"
    npm install
fi

echo -e "${GREEN}✓ 前端环境就绪${NC}"
cd ..

echo ""
echo -e "${GREEN}==========================================${NC}"
echo -e "${GREEN}✓ 开发环境启动完成！${NC}"
echo -e "${GREEN}==========================================${NC}"
echo ""
echo -e "${BLUE}服务状态:${NC}"
echo "  • PostgreSQL:   ${GREEN}运行中${NC} (端口: 5432)"
echo "  • Meilisearch:  ${GREEN}运行中${NC} (端口: 7700)"
echo "  • Redis:        ${GREEN}运行中${NC} (端口: 6379)"
echo ""
echo -e "${BLUE}启动命令:${NC}"
echo ""
echo "  ${YELLOW}终端 1 - 启动后端:${NC}"
echo "  source .venv/bin/activate"
echo "  uvicorn paper_acquisition_skills.main:app --reload"
echo ""
echo "  ${YELLOW}终端 2 - 启动前端:${NC}"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo -e "${BLUE}访问地址:${NC}"
echo "  • 前端界面:     http://localhost:3000"
echo "  • 后端 API:     http://localhost:8000"
echo "  • API 文档:     http://localhost:8000/docs"
echo "  • 健康检查:     http://localhost:8000/health"
echo ""
echo -e "${BLUE}常用命令:${NC}"
echo "  ./scripts/dev-stop.sh     # 停止基础设施服务"
echo "  ./scripts/dev-logs.sh     # 查看服务日志"
echo "  ./scripts/dev-status.sh   # 查看服务状态"
echo ""
