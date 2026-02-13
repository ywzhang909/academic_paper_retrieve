# Paper Acquisition Skills - 安装部署指南

## 系统要求

- **Python**: 3.12+
- **Node.js**: 20+
- **Docker & Docker Compose**: 最新版本
- **内存**: 至少 4GB RAM
- **磁盘**: 至少 10GB 可用空间

## 快速开始（推荐）

### 方式一：一键安装脚本

#### Windows
```powershell
# 以管理员身份运行 PowerShell
.\scripts\setup.bat
```

#### Linux/macOS
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 方式二：Docker Compose（完整部署）

```bash
# 1. 克隆仓库
git clone https://github.com/your-org/paper-acquisition-skills.git
cd paper-acquisition-skills

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置你的数据库密码和 API 密钥

# 3. 启动所有服务
docker-compose up -d

# 4. 运行数据库迁移
docker-compose exec backend alembic upgrade head

# 5. 访问应用
# 前端: http://localhost:3000
# 后端 API: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 方式三：手动安装（开发环境）

#### 1. 安装 uv（Python 包管理器）

```bash
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 2. 配置 Python 环境

```bash
# 创建虚拟环境并安装依赖
uv venv
uv pip install -e ".[dev]"

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
```

#### 3. 配置 npm 国内源

```bash
cd frontend

# 方式1: 使用 nrm 管理 registry
npm install -g nrm
nrm use taobao

# 方式2: 直接设置 registry
npm config set registry https://registry.npmmirror.com

# 方式3: 使用项目中的 .npmrc（已配置）
# 直接安装依赖即可
npm install
```

#### 4. 启动基础设施

```bash
# 回到项目根目录
cd ..

# 启动 PostgreSQL, Meilisearch, Redis
docker-compose up -d postgres meilisearch redis
```

#### 5. 运行数据库迁移

```bash
alembic upgrade head
```

#### 6. 启动服务

```bash
# 终端 1: 启动后端
uvicorn paper_acquisition_skills.main:app --reload

# 终端 2: 启动前端
cd frontend
npm run dev
```

## 国内网络优化

### uv 使用清华镜像

已配置 `uv.toml`：
```toml
[pip]
index-url = "https://pypi.tuna.tsinghua.edu.cn/simple"
```

### npm 使用淘宝镜像

已配置 `frontend/.npmrc`：
```
registry=https://registry.npmmirror.com
disturl=https://npmmirror.com/dist
```

### Docker 使用国内镜像

在 Linux 上配置 Docker 国内镜像：
```bash
# 创建或编辑 daemon.json
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json <<-'EOF'
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com",
    "https://mirror.baidubce.com"
  ]
}
EOF

sudo systemctl daemon-reload
sudo systemctl restart docker
```

## 环境变量配置

编辑 `.env` 文件：

```env
# 应用配置
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production

# 数据库
DATABASE_URL=postgresql+asyncpg://pas:pas_secret@localhost:5432/pas_db

# Meilisearch
MEILISEARCH_URL=http://localhost:7700
MEILISEARCH_API_KEY=pas_meili_master_key

# Redis
REDIS_URL=redis://localhost:6379

# 外部 API（可选）
OPENALEX_API_KEY=your_key_here
SEMANTIC_SCHOLAR_API_KEY=your_key_here

# 文件存储
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=104857600
```

## 常用命令

### 数据库管理

```bash
# 创建迁移
alembic revision --autogenerate -m "description"

# 运行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

### Docker 管理

```bash
# 查看日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend

# 重启服务
docker-compose restart backend

# 停止所有服务
docker-compose down

# 停止并删除数据卷（谨慎使用！）
docker-compose down -v
```

### 开发工具

```bash
# 代码格式化
ruff format .
ruff check . --fix

# 类型检查
mypy paper_acquisition_skills

# 运行测试
pytest

# 前端代码检查
cd frontend
npm run lint
npm run format
```

## 部署到生产环境

### 使用 Docker Compose Production

```bash
# 1. 配置生产环境变量
cp .env.example .env
# 编辑 .env，设置强密码和正确的配置

# 2. 启动生产环境
docker-compose -f docker-compose.prod.yml up -d

# 3. 运行数据库迁移
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head

# 4. 查看日志
docker-compose -f docker-compose.prod.yml logs -f
```

### 使用脚本快速启动

```bash
# Windows
.\scripts\start.bat

# Linux/macOS
chmod +x scripts/start.sh
./scripts/start.sh
```

## 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| 前端 | 3000 | React 开发服务器 |
| 后端 API | 8000 | FastAPI |
| PostgreSQL | 5432 | 数据库 |
| Meilisearch | 7700 | 搜索引擎 |
| Redis | 6379 | 缓存 |
| Nginx (生产) | 80 | Web 服务器 |

## 故障排除

### 1. Docker 服务启动失败

```bash
# 检查 Docker 状态
docker-compose ps

# 查看详细日志
docker-compose logs postgres
docker-compose logs backend
```

### 2. 数据库连接失败

确保 PostgreSQL 已启动：
```bash
docker-compose up -d postgres
docker-compose exec postgres pg_isready -U pas
```

### 3. 前端依赖安装慢

检查 npm 镜像配置：
```bash
npm config get registry
# 应该输出: https://registry.npmmirror.com
```

### 4. Python 依赖安装慢

检查 uv 配置：
```bash
uv pip config get index-url
```

### 5. 端口冲突

如果端口被占用，修改 `.env` 或 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "8080:8000"  # 使用 8080 代替 8000
```

## 更新到最新版本

```bash
# 拉取最新代码
git pull origin main

# 更新 Python 依赖
uv pip install -e ".[dev]"

# 更新前端依赖
cd frontend && npm install

# 运行数据库迁移
cd ..
alembic upgrade head

# 重启服务
docker-compose restart
```

## 卸载

```bash
# 停止并删除所有容器
docker-compose down -v

# 删除虚拟环境
rm -rf .venv

# 删除前端 node_modules
cd frontend && rm -rf node_modules
```

## 获取更多帮助

- 查看 API 文档: http://localhost:8000/docs
- 提交 Issue: https://github.com/your-org/paper-acquisition-skills/issues
- 查看 README: [README_DEV.md](README_DEV.md)
