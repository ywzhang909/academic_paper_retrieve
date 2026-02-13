# Paper Acquisition Skills - 开发环境配置完成

## ✅ 已完成配置

### 1. Docker 基础设施配置

**文件**: `docker-compose.infra.yml`

包含服务：
- ✅ PostgreSQL 15 (端口: 5432)
- ✅ Meilisearch 1.10 (端口: 7700)
- ✅ Redis 7 (端口: 6379)

特点：
- 数据持久化（Docker Volumes）
- 健康检查
- 自动重启

### 2. 开发脚本（Linux/macOS + Windows）

| 脚本 | 功能 |
|------|------|
| `dev-start.sh/bat` | 一键启动开发环境 |
| `dev-stop.sh/bat` | 停止基础设施服务 |
| `dev-logs.sh/bat` | 查看服务日志 |
| `dev-status.sh/bat` | 检查服务状态 |
| `setup.sh/bat` | 完整安装脚本 |
| `start.sh/bat` | 快速启动（包含服务） |

### 3. 完整 Docker 部署配置

**文件**:
- `docker-compose.yml` - 开发环境（含前后端）
- `docker-compose.prod.yml` - 生产环境
- `Dockerfile.backend` - 后端生产镜像
- `Dockerfile.backend.dev` - 后端开发镜像
- `frontend/Dockerfile` - 前端生产镜像
- `frontend/Dockerfile.dev` - 前端开发镜像

### 4. 环境配置

**文件**:
- `.env.example` - 环境变量模板
- `uv.toml` - UV 包管理器配置（国内镜像）
- `frontend/.npmrc` - npm 国内镜像配置

### 5. 数据库迁移

**文件**:
- `alembic.ini` - Alembic 配置
- `alembic/env.py` - 迁移环境
- `alembic/versions/001_initial.py` - 初始迁移

### 6. 文档

- ✅ `DEVELOPMENT.md` - 本地开发指南
- ✅ `DEPLOYMENT.md` - 部署指南
- ✅ `PROJECT_STRUCTURE.md` - 项目结构说明
- ✅ `README_DEV.md` - 开发 README

---

## 🚀 使用方法

### 方式一：推荐 - 本地开发（前后端本地运行，依赖 Docker）

```bash
# 1. 启动开发环境（自动配置所有依赖）
./scripts/dev-start.sh

# 2. 终端 1：启动后端
source .venv/bin/activate
uvicorn paper_acquisition_skills.main:app --reload

# 3. 终端 2：启动前端
cd frontend
npm run dev

# 4. 访问
# 前端: http://localhost:3000
# 后端: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 方式二：Docker 完整部署（前后端都在 Docker）

```bash
# 1. 启动所有服务
docker-compose up -d

# 2. 运行数据库迁移
docker-compose exec backend alembic upgrade head

# 3. 访问
# 前端: http://localhost:3000
# 后端: http://localhost:8000
```

### 方式三：生产部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 设置生产配置

# 2. 启动生产环境
docker-compose -f docker-compose.prod.yml up -d

# 3. 运行迁移
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head
```

---

## 📁 目录结构

```
paper-acquisition-skills/
├── 📄 配置
│   ├── .env.example              # 环境变量模板
│   ├── docker-compose.infra.yml  # 基础设施 Docker
│   ├── docker-compose.yml        # 完整开发 Docker
│   ├── docker-compose.prod.yml   # 生产 Docker
│   ├── uv.toml                   # UV 配置
│   └── alembic.ini               # 数据库迁移配置
│
├── 🐳 Docker 文件
│   ├── Dockerfile.backend
│   ├── Dockerfile.backend.dev
│   └── frontend/
│       ├── Dockerfile
│       ├── Dockerfile.dev
│       └── nginx.conf
│
├── 📜 脚本 (scripts/)
│   ├── dev-start.sh/bat      # 启动开发环境
│   ├── dev-stop.sh/bat       # 停止服务
│   ├── dev-logs.sh/bat       # 查看日志
│   ├── dev-status.sh/bat     # 状态检查
│   ├── setup.sh/bat          # 完整安装
│   └── start.sh/bat          # 快速启动
│
├── 📚 文档
│   ├── DEVELOPMENT.md        # 开发指南
│   ├── DEPLOYMENT.md         # 部署指南
│   └── PROJECT_STRUCTURE.md  # 项目结构
│
└── 🔧 源码
    ├── paper_acquisition_skills/   # 后端
    └── frontend/                    # 前端
```

---

## 🎯 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| 前端 (本地) | 3000 | React 开发服务器 |
| 后端 (本地) | 8000 | FastAPI |
| PostgreSQL | 5432 | 数据库 |
| Meilisearch | 7700 | 搜索引擎 |
| Redis | 6379 | 缓存 |

---

## 🌐 国内镜像配置

### Python (uv)
- 清华 PyPI 镜像: `https://pypi.tuna.tsinghua.edu.cn/simple`
- 配置文件: `uv.toml`

### npm
- 淘宝镜像: `https://registry.npmmirror.com`
- 配置文件: `frontend/.npmrc`

---

## 📝 常用命令速查

### 基础设施管理
```bash
# 启动
./scripts/dev-start.sh

# 停止
./scripts/dev-stop.sh

# 查看日志
./scripts/dev-logs.sh

# 查看状态
./scripts/dev-status.sh
```

### Docker 命令
```bash
# 只启动基础设施
docker-compose -f docker-compose.infra.yml up -d

# 查看日志
docker-compose -f docker-compose.infra.yml logs -f

# 停止
docker-compose -f docker-compose.infra.yml down
```

### 后端开发
```bash
# 激活虚拟环境
source .venv/bin/activate

# 启动后端
uvicorn paper_acquisition_skills.main:app --reload

# 运行迁移
alembic upgrade head

# 代码格式化
ruff format .
```

### 前端开发
```bash
cd frontend

# 安装依赖
npm install

# 启动
npm run dev

# 代码检查
npm run lint
```

---

## 🔧 故障排除

### Docker 服务启动失败
```bash
# 检查 Docker 状态
docker info

# 查看日志
docker-compose -f docker-compose.infra.yml logs
```

### 后端启动失败
```bash
# 检查依赖
source .venv/bin/activate
python -c "import fastapi"

# 重新安装
uv pip install -e ".[dev]"
```

### 前端启动失败
```bash
cd frontend
rm -rf node_modules
npm install
```

---

## ⚠️ 注意事项

1. **首次启动需要几分钟**下载 Docker 镜像和安装依赖
2. **确保 Docker 已启动**再运行脚本
3. **端口冲突**时修改 `docker-compose.infra.yml` 和 `.env`
4. **数据持久化**通过 Docker Volumes，删除容器不会丢失数据

---

## 📖 详细文档

- [开发指南](DEVELOPMENT.md) - 完整的本地开发说明
- [部署指南](DEPLOYMENT.md) - 生产环境部署
- [项目结构](PROJECT_STRUCTURE.md) - 代码组织结构

---

## ✨ 特性

- ✅ 一键启动开发环境
- ✅ 依赖服务 Docker 化
- ✅ 热重载支持（前后端）
- ✅ 国内镜像加速
- ✅ 健康检查
- ✅ 自动数据库迁移
- ✅ 跨平台支持（Linux/macOS/Windows）

---

**现在可以开始使用：**

```bash
./scripts/dev-start.sh
```
