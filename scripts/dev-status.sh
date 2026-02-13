#!/bin/bash

# Paper Acquisition Skills - 服务状态检查脚本

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}Paper Acquisition Skills - 服务状态${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

# 检查 Docker
echo -e "${YELLOW}Docker 状态:${NC}"
if docker info &> /dev/null; then
    echo -e "  ${GREEN}✓${NC} Docker 运行正常"
else
    echo -e "  ${RED}✗${NC} Docker 未运行"
    exit 1
fi
echo ""

# 检查基础设施服务
echo -e "${YELLOW}基础设施服务:${NC}"

# PostgreSQL
if docker ps | grep -q "pas-postgres"; then
    if docker exec pas-postgres pg_isready -U pas > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} PostgreSQL   运行中 (端口: 5432)"
    else
        echo -e "  ${YELLOW}!${NC} PostgreSQL   启动中..."
    fi
else
    echo -e "  ${RED}✗${NC} PostgreSQL   未运行"
fi

# Meilisearch
if docker ps | grep -q "pas-meilisearch"; then
    if curl -s http://localhost:7700/health > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} Meilisearch  运行中 (端口: 7700)"
    else
        echo -e "  ${YELLOW}!${NC} Meilisearch  启动中..."
    fi
else
    echo -e "  ${RED}✗${NC} Meilisearch  未运行"
fi

# Redis
if docker ps | grep -q "pas-redis"; then
    if docker exec pas-redis redis-cli ping > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} Redis        运行中 (端口: 6379)"
    else
        echo -e "  ${YELLOW}!${NC} Redis        启动中..."
    fi
else
    echo -e "  ${RED}✗${NC} Redis        未运行"
fi

echo ""

# 检查本地服务
echo -e "${YELLOW}本地开发服务:${NC}"

# 后端
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "  ${GREEN}✓${NC} 后端 API     运行中 (端口: 8000)"
else
    echo -e "  ${RED}✗${NC} 后端 API     未运行"
    echo -e "     ${YELLOW}提示:${NC} source .venv/bin/activate && uvicorn paper_acquisition_skills.main:app --reload"
fi

# 前端
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "  ${GREEN}✓${NC} 前端界面   运行中 (端口: 3000)"
else
    echo -e "  ${RED}✗${NC} 前端界面   未运行"
    echo -e "     ${YELLOW}提示:${NC} cd frontend && npm run dev"
fi

echo ""

# 检查虚拟环境
echo -e "${YELLOW}Python 环境:${NC}"
if [ -d ".venv" ]; then
    echo -e "  ${GREEN}✓${NC} 虚拟环境已创建"
    if [ -f ".venv/bin/activate" ] || [ -f ".venv/Scripts/activate" ]; then
        echo -e "  ${GREEN}✓${NC} 虚拟环境可用"
    fi
else
    echo -e "  ${RED}✗${NC} 虚拟环境未创建"
    echo -e "     ${YELLOW}提示:${NC} uv venv"
fi

echo ""

# 检查前端依赖
echo -e "${YELLOW}前端环境:${NC}"
if [ -d "frontend/node_modules" ]; then
    echo -e "  ${GREEN}✓${NC} 前端依赖已安装"
else
    echo -e "  ${RED}✗${NC} 前端依赖未安装"
    echo -e "     ${YELLOW}提示:${NC} cd frontend && npm install"
fi

echo ""
echo -e "${BLUE}==========================================${NC}"

# 显示快速操作
echo ""
echo -e "${YELLOW}快速操作:${NC}"
echo "  ./scripts/dev-start.sh    # 启动基础设施"
echo "  ./scripts/dev-stop.sh     # 停止基础设施"
echo "  ./scripts/dev-logs.sh     # 查看日志"
echo ""
