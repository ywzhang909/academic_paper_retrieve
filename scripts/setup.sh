#!/bin/bash

set -e

echo "=========================================="
echo "Paper Acquisition Skills - 安装部署脚本"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查 uv
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}[1/6] 正在安装 uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
else
    echo -e "${GREEN}[1/6] uv 已安装${NC}"
fi

# 创建虚拟环境并安装依赖
echo -e "${YELLOW}[2/6] 创建 Python 虚拟环境并安装依赖...${NC}"
uv venv
source .venv/bin/activate || . .venv/Scripts/activate

uv pip install -e ".[dev]"

# 配置 npm 国内源
echo -e "${YELLOW}[3/6] 配置 npm 国内源...${NC}"
cd frontend

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}错误: Node.js 未安装，请先安装 Node.js 20+${NC}"
    exit 1
fi

# 配置 npm 国内源
npm config set registry https://registry.npmmirror.com
echo -e "${GREEN}npm 源已设置为: https://registry.npmmirror.com${NC}"

# 创建 .npmrc 文件
cat > .npmrc << EOF
registry=https://registry.npmmirror.com
disturl=https://npmmirror.com/dist
chromedriver_cdnurl=https://npmmirror.com/mirrors/chromedriver
EOF

# 安装前端依赖
echo -e "${YELLOW}[4/6] 安装前端依赖...${NC}"
npm install

cd ..

# 创建环境文件
echo -e "${YELLOW}[5/6] 创建环境配置文件...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}已创建 .env 文件，请编辑配置您的数据库和 API 密钥${NC}"
fi

# 创建上传目录
echo -e "${YELLOW}[6/6] 创建上传目录...${NC}"
mkdir -p uploads

# 启动 Docker 服务
echo ""
echo "=========================================="
echo "启动基础设施服务 (PostgreSQL, Meilisearch, Redis)..."
echo "=========================================="
if command -v docker-compose &> /dev/null || command -v docker &> /dev/null; then
    docker-compose up -d postgres meilisearch redis || echo -e "${YELLOW}警告: Docker 服务启动失败${NC}"
else
    echo -e "${YELLOW}警告: Docker 未安装，跳过基础设施启动${NC}"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}安装完成！${NC}"
echo "=========================================="
echo ""
echo "使用方法:"
echo "  1. 启动后端: uvicorn paper_acquisition_skills.main:app --reload"
echo "  2. 启动前端: cd frontend && npm run dev"
echo "  3. 访问: http://localhost:3000"
echo ""
echo "数据库迁移:"
echo "  alembic upgrade head"
echo ""
