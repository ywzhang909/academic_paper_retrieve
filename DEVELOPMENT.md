# Paper Acquisition Skills - 本地开发指南

## 快速开始

### 1. 一键启动开发环境

```bash
# Linux/macOS
./scripts/dev-start.sh

# Windows
scripts\dev-start.bat
```

这个脚本会自动完成：
- ✅ 检查 Docker 状态
- ✅ 创建 `.env` 配置文件
- ✅ 启动 PostgreSQL、Meilisearch、Redis（Docker）
- ✅ 等待服务就绪
- ✅ 创建 Python 虚拟环境（uv）
- ✅ 安装 Python 依赖
- ✅ 运行数据库迁移（Alembic）
- ✅ 检查前端环境

### 2. 启动后端服务

```bash
# 激活虚拟环境
source .venv/bin/activate  # Linux/macOS
# 或
.venv\Scripts\activate     # Windows

# 启动后端（热重载）
uvicorn paper_acquisition_skills.main:app --reload
```

后端服务将运行在：**http://localhost:8000**

### 3. 启动前端服务

```bash
cd frontend

# 安装依赖（如果还没安装）
npm install

# 启动前端（热重载）
npm run dev
```

前端服务将运行在：**http://localhost:3000**

## 开发脚本

### 基础设施管理

```bash
# 启动基础设施服务（Docker）
./scripts/dev-start.sh        # Linux/macOS
scripts\dev-start.bat         # Windows

# 停止基础设施服务
./scripts/dev-stop.sh         # Linux/macOS
scripts\dev-stop.bat          # Windows

# 查看服务状态
./scripts/dev-status.sh       # Linux/macOS
scripts\dev-status.bat        # Windows

# 查看服务日志
./scripts/dev-logs.sh         # Linux/macOS
scripts\dev-logs.bat          # Windows
```

### Docker 命令

```bash
# 只启动基础设施（PostgreSQL, Meilisearch, Redis）
docker-compose -f docker-compose.infra.yml up -d

# 查看基础设施日志
docker-compose -f docker-compose.infra.yml logs -f

# 停止基础设施
docker-compose -f docker-compose.infra.yml down

# 完全删除（包括数据卷！）
docker-compose -f docker-compose.infra.yml down -v
```

## 服务架构

```
┌─────────────────────────────────────────────────────┐
│                  本地开发环境                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐         ┌──────────────┐         │
│  │   前端       │         │   后端       │         │
│  │  (React)     │◄───────►│  (FastAPI)   │         │
│  │  端口: 3000  │         │  端口: 8000  │         │
│  └──────────────┘         └──────┬───────┘         │
│                                  │                  │
│         ┌────────────────────────┼────────┐        │
│         │                        │        │        │
│         ▼                        ▼        ▼        │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────┐   │
│  │ PostgreSQL  │  │ Meilisearch │  │  Redis   │   │
│  │   端口:5432 │  │  端口:7700  │  │ 端口:6379│   │
│  └─────────────┘  └─────────────┘  └──────────┘   │
│         ▲                ▲              ▲        │
│         └────────────────┴──────────────┘        │
│                    (Docker)                       │
└─────────────────────────────────────────────────────┘
```

## 环境配置

### 环境变量

复制 `.env.example` 为 `.env` 并根据需要修改：

```bash
cp .env.example .env
```

关键配置项：

```env
# 数据库 (Docker)
DATABASE_URL=postgresql+asyncpg://pas:pas_secret@localhost:5432/pas_db

# Meilisearch (Docker)
MEILISEARCH_URL=http://localhost:7700
MEILISEARCH_API_KEY=pas_meili_master_key

# Redis (Docker)
REDIS_URL=redis://localhost:6379

# 前端 API 地址
VITE_API_URL=http://localhost:8000
```

### 修改服务端口

如果端口冲突，编辑 `docker-compose.infra.yml`：

```yaml
services:
  postgres:
    ports:
      - "5433:5432"  # 改为 5433
  
  meilisearch:
    ports:
      - "7701:7700"  # 改为 7701
  
  redis:
    ports:
      - "6380:6379"  # 改为 6380
```

然后同步修改 `.env`：

```env
DATABASE_URL=postgresql+asyncpg://pas:pas_secret@localhost:5433/pas_db
MEILISEARCH_URL=http://localhost:7701
REDIS_URL=redis://localhost:6380
```

## 数据库迁移

```bash
# 激活虚拟环境
source .venv/bin/activate

# 创建迁移
alembic revision --autogenerate -m "描述"

# 运行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1

# 查看历史
alembic history
```

## 常用命令

### 后端开发

```bash
# 代码格式化
ruff format .
ruff check . --fix

# 类型检查
mypy paper_acquisition_skills

# 运行测试
pytest

# 查看依赖树
uv pip tree
```

### 前端开发

```bash
cd frontend

# 代码检查
npm run lint

# 代码格式化
npm run format

# 类型检查
npx tsc --noEmit

# 构建生产版本
npm run build
```

## 故障排除

### 1. Docker 服务启动失败

```bash
# 检查 Docker 状态
docker info

# 查看具体错误
docker-compose -f docker-compose.infra.yml logs

# 重启服务
docker-compose -f docker-compose.infra.yml restart
```

### 2. 数据库连接失败

```bash
# 检查 PostgreSQL 是否运行
docker ps | grep pas-postgres

# 手动连接测试
docker exec -it pas-postgres psql -U pas -d pas_db

# 重置数据库（谨慎！）
docker-compose -f docker-compose.infra.yml down -v
docker-compose -f docker-compose.infra.yml up -d
```

### 3. 后端启动失败

```bash
# 检查依赖是否安装
source .venv/bin/activate
python -c "import fastapi"

# 重新安装依赖
uv pip install -e ".[dev]"

# 检查端口占用
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows
```

### 4. 前端启动失败

```bash
cd frontend

# 清除缓存重新安装
rm -rf node_modules package-lock.json
npm install

# 检查 Node.js 版本
node --version  # 需要 v20+
```

## 开发工作流

### 日常开发流程

```bash
# 1. 启动基础设施（如果未启动）
./scripts/dev-start.sh

# 2. 终端 1：启动后端
source .venv/bin/activate
uvicorn paper_acquisition_skills.main:app --reload

# 3. 终端 2：启动前端
cd frontend
npm run dev

# 4. 开始开发！
# 前端: http://localhost:3000
# 后端: http://localhost:8000
```

### 提交代码前

```bash
# 1. 代码格式化
ruff format .
ruff check . --fix

# 2. 类型检查
mypy paper_acquisition_skills

# 3. 运行测试
pytest

# 4. 前端检查
cd frontend
npm run lint
```

## 网络配置

### 国内镜像

已配置国内镜像加速：

- **Python (uv)**: 清华 PyPI 镜像 (`uv.toml`)
- **npm**: 淘宝 npm 镜像 (`frontend/.npmrc`)

如需修改，编辑对应配置文件。

## 数据持久化

Docker 数据卷位置：

- **PostgreSQL**: `postgres_data`
- **Meilisearch**: `meilisearch_data`
- **Redis**: `redis_data`

上传文件存储在项目目录的 `uploads/` 文件夹。

## 安全提示

⚠️ **开发环境配置**：
- 默认使用弱密码（`pas_secret`）
- 仅在本地开发使用
- 生产环境请修改所有密码

⚠️ **数据备份**：
- 定期备份 `uploads/` 目录
- 重要数据备份 Docker 卷
