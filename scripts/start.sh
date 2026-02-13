#!/bin/bash

set -e

echo "=========================================="
echo "Paper Acquisition Skills - 快速启动"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查 .env 文件
if [ ! -f .env ]; then
    echo -e "${YELLOW}创建环境配置文件...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}请编辑 .env 文件配置您的数据库和 API 密钥${NC}"
    echo ""
fi

# 启动基础设施
echo -e "${YELLOW}启动基础设施服务 (PostgreSQL, Meilisearch, Redis)...${NC}"
docker-compose up -d postgres meilisearch redis

if [ $? -ne 0 ]; then
    echo -e "${RED}错误: Docker 服务启动失败${NC}"
    echo "请确保 Docker 已安装并运行"
    exit 1
fi

echo ""
echo "等待服务启动..."
sleep 5

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}创建 Python 虚拟环境...${NC}"
    uv venv
fi

# 激活虚拟环境
echo -e "${YELLOW}运行数据库迁移...${NC}"
source .venv/bin/activate 2>/dev/null || . .venv/Scripts/activate

# 检查 alembic 是否安装
if ! command -v alembic &> /dev/null; then
    echo -e "${YELLOW}安装依赖...${NC}"
    uv pip install -e ".[dev]"
fi

# 运行迁移
alembic upgrade head || echo -e "${YELLOW}警告: 数据库迁移失败${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}启动完成!${NC}"
echo "=========================================="
echo ""
echo "服务地址:"
echo "  - 前端: http://localhost:3000"
echo "  - 后端 API: http://localhost:8000"
echo "  - API 文档: http://localhost:8000/docs"
echo "  - PostgreSQL: localhost:5432"
echo "  - Meilisearch: localhost:7700"
echo "  - Redis: localhost:6379"
echo ""
echo "命令提示:"
echo "  - 启动后端: uvicorn paper_acquisition_skills.main:app --reload"
echo "  - 启动前端: cd frontend && npm run dev"
echo "  - 查看日志: docker-compose logs -f"
echo "  - 停止服务: docker-compose down"
echo ""

# 询问是否启动开发服务器
read -p "是否启动开发服务器? (y/n): " START_DEV
if [[ $START_DEV =~ ^[Yy]$ ]]; then
    echo "启动后端服务器..."
    gnome-terminal -- bash -c "source .venv/bin/activate && uvicorn paper_acquisition_skills.main:app --reload; exec bash" 2>/dev/null || \
    xterm -e "source .venv/bin/activate && uvicorn paper_acquisition_skills.main:app --reload" 2>/dev/null || \
    echo "请手动启动后端: uvicorn paper_acquisition_skills.main:app --reload" &
    
    echo "启动前端服务器..."
    cd frontend
    gnome-terminal -- bash -c "npm run dev; exec bash" 2>/dev/null || \
    xterm -e "npm run dev" 2>/dev/null || \
    echo "请手动启动前端: cd frontend && npm run dev" &
    cd ..
fi

echo ""
echo -e "${GREEN}完成!${NC}"
