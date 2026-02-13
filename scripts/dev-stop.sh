#!/bin/bash

# Paper Acquisition Skills - 停止开发环境脚本

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}停止 Paper Acquisition Skills 开发环境${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# 检查 Docker
echo -e "${YELLOW}检查 Docker 服务...${NC}"
if ! docker info &> /dev/null; then
    echo -e "${RED}Docker 未运行${NC}"
    exit 1
fi

# 询问是否停止
echo ""
echo "此操作将停止以下服务:"
echo "  • PostgreSQL"
echo "  • Meilisearch"
echo "  • Redis"
echo ""
read -p "是否继续? (y/N): " confirm
if [[ ! $confirm =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}已取消${NC}"
    exit 0
fi

echo ""
echo -e "${YELLOW}正在停止基础设施服务...${NC}"
docker-compose -f docker-compose.infra.yml down

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}==========================================${NC}"
    echo -e "${GREEN}✓ 服务已停止${NC}"
    echo -e "${GREEN}==========================================${NC}"
    echo ""
    echo -e "${BLUE}数据卷保留:${NC}"
    echo "  • postgres_data    (PostgreSQL 数据)"
    echo "  • meilisearch_data (Meilisearch 数据)"
    echo "  • redis_data       (Redis 数据)"
    echo ""
    echo -e "${YELLOW}如需删除数据，请运行:${NC}"
    echo "  docker-compose -f docker-compose.infra.yml down -v"
    echo ""
else
    echo -e "${RED}停止服务时出错${NC}"
    exit 1
fi
