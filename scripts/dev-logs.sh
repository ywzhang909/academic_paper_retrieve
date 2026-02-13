#!/bin/bash

# Paper Acquisition Skills - 查看日志脚本

set -e

BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# 显示帮助
show_help() {
    echo "用法: $0 [服务名]"
    echo ""
    echo "查看基础设施服务日志"
    echo ""
    echo "可用服务:"
    echo "  postgres     PostgreSQL 数据库"
    echo "  meilisearch  Meilisearch 搜索引擎"
    echo "  redis        Redis 缓存"
    echo "  all          所有服务"
    echo ""
    echo "示例:"
    echo "  $0 postgres      # 查看 PostgreSQL 日志"
    echo "  $0 all           # 查看所有服务日志"
    echo "  $0               # 交互式选择"
}

# 如果没有参数，显示交互式菜单
if [ $# -eq 0 ]; then
    echo -e "${BLUE}==========================================${NC}"
    echo -e "${BLUE}Paper Acquisition Skills - 服务日志${NC}"
    echo -e "${BLUE}==========================================${NC}"
    echo ""
    echo "请选择服务:"
    echo "  1) PostgreSQL"
    echo "  2) Meilisearch"
    echo "  3) Redis"
    echo "  4) 所有服务"
    echo "  5) 退出"
    echo ""
    read -p "请输入选项 (1-5): " choice
    
    case $choice in
        1) SERVICE="postgres" ;;
        2) SERVICE="meilisearch" ;;
        3) SERVICE="redis" ;;
        4) SERVICE="all" ;;
        5) exit 0 ;;
        *) echo "无效选项"; exit 1 ;;
    esac
else
    SERVICE=$1
fi

# 查看日志
echo -e "${YELLOW}查看日志 (按 Ctrl+C 退出)...${NC}"
echo ""

if [ "$SERVICE" = "all" ]; then
    docker-compose -f docker-compose.infra.yml logs -f
else
    docker-compose -f docker-compose.infra.yml logs -f "$SERVICE"
fi
