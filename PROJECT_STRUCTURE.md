# Paper Acquisition Skills - 项目结构

```
paper-acquisition-skills/
├── 📄 项目配置文件
│   ├── pyproject.toml              # Python 依赖配置
│   ├── uv.toml                     # UV 包管理器配置（国内镜像）
│   ├── alembic.ini                 # 数据库迁移配置
│   ├── .env.example                # 环境变量模板
│   ├── .python-version             # Python 版本 3.12
│   └── docker-compose.yml          # Docker 开发环境
│   └── docker-compose.prod.yml     # Docker 生产环境
│
├── 🐍 后端 (FastAPI)
│   └── paper_acquisition_skills/
│       ├── __init__.py
│       ├── main.py                 # FastAPI 应用入口
│       │
│       ├── core/                   # 核心配置
│       │   ├── __init__.py
│       │   ├── config.py           # 应用配置
│       │   └── exceptions.py       # 自定义异常
│       │
│       ├── models/                 # 数据模型
│       │   ├── __init__.py
│       │   ├── paper.py            # SQLAlchemy 模型
│       │   └── schemas.py          # Pydantic 模型
│       │
│       ├── db/                     # 数据库
│       │   ├── __init__.py
│       │   └── session.py          # 数据库会话
│       │
│       ├── api/                    # API 路由
│       │   ├── __init__.py
│       │   └── routes.py           # RESTful API 端点
│       │
│       ├── services/               # 业务逻辑
│       │   ├── __init__.py
│       │   └── paper_service.py    # 论文服务
│       │
│       ├── skills/                 # 技能模块
│       │   ├── __init__.py
│       │   └── metadata_extractor.py  # PDF 元数据提取
│       │
│       └── utils/                  # 工具函数
│           └── __init__.py
│
├── ⚛️ 前端 (React + TypeScript)
│   └── frontend/
│       ├── package.json            # Node.js 依赖
│       ├── tsconfig.json           # TypeScript 配置
│       ├── vite.config.ts          # Vite 构建配置
│       ├── tailwind.config.js      # Tailwind CSS 配置
│       ├── postcss.config.js       # PostCSS 配置
│       ├── index.html              # HTML 入口
│       ├── .npmrc                  # npm 国内源配置
│       │
│       ├── src/
│       │   ├── main.tsx            # React 入口
│       │   ├── index.css           # 全局样式
│       │   ├── routeTree.gen.ts    # 路由生成文件
│       │   │
│       │   ├── components/         # 组件
│       │   │   └── layout/
│       │   │       └── MainLayout.tsx   # 主布局
│       │   │
│       │   ├── pages/              # 页面
│       │   │   ├── Dashboard.tsx   # 首页仪表板
│       │   │   ├── Library.tsx     # 文献库
│       │   │   ├── Search.tsx      # 智能检索
│       │   │   ├── PaperDetail.tsx # 文献详情
│       │   │   └── Collections.tsx # 收藏夹
│       │   │
│       │   ├── routes/             # 路由配置
│       │   │   ├── __root.tsx
│       │   │   ├── index.tsx
│       │   │   ├── library.tsx
│       │   │   ├── search.tsx
│       │   │   ├── collections.tsx
│       │   │   └── papers.$paperId.tsx
│       │   │
│       │   └── api/                # API 客户端
│       │       └── client.ts
│       │
│       ├── Dockerfile              # 前端生产镜像
│       ├── Dockerfile.dev          # 前端开发镜像
│       └── nginx.conf              # Nginx 配置
│
├── 🗄️ 数据库迁移
│   └── alembic/
│       ├── env.py                  # Alembic 环境配置
│       ├── script.py.mako          # 迁移脚本模板
│       └── versions/               # 迁移版本
│           ├── .gitkeep
│           └── 001_initial.py      # 初始迁移
│
├── 🐳 Docker 配置
│   ├── Dockerfile.backend          # 后端生产镜像
│   ├── Dockerfile.backend.dev      # 后端开发镜像
│   ├── docker-compose.yml          # 开发环境编排
│   └── docker-compose.prod.yml     # 生产环境编排
│
├── 📜 脚本
│   └── scripts/
│       ├── setup.bat               # Windows 安装脚本
│       ├── setup.sh                # Linux/macOS 安装脚本
│       ├── start.bat               # Windows 启动脚本
│       └── start.sh                # Linux/macOS 启动脚本
│
└── 📚 文档
    ├── README.md                   # 项目 README
    ├── README_DEV.md               # 开发文档
    ├── DEPLOYMENT.md               # 部署指南
    ├── AGENTS.md                   # AI 编码指南
    └── .env.example                # 环境变量示例
```

## 技术栈

### 后端
- **框架**: FastAPI 0.115+
- **数据库**: PostgreSQL 15 + SQLAlchemy 2.0 (异步)
- **搜索**: Meilisearch 1.10
- **缓存**: Redis 7
- **ORM**: SQLAlchemy 2.0 with asyncpg
- **迁移**: Alembic
- **包管理**: UV (国内镜像)
- **工作流**: Prefect 3.1+

### 前端
- **框架**: React 18 + TypeScript 5
- **路由**: TanStack Router
- **状态**: TanStack Query + Zustand
- **样式**: Tailwind CSS 3.4
- **构建**: Vite 6
- **UI 组件**: Radix UI
- **包管理**: npm (淘宝镜像)

### 基础设施
- **容器化**: Docker + Docker Compose
- **Web 服务器**: Nginx (生产)
- **数据库**: PostgreSQL 15
- **搜索引擎**: Meilisearch 1.10
- **缓存**: Redis 7

## 核心功能

### 已实现 ✅
1. **文献管理**
   - PDF 上传和元数据提取
   - 文献列表和详情查看
   - 标签和收藏夹管理

2. **智能检索**
   - 语义搜索界面
   - 高级筛选条件
   - 搜索结果展示

3. **用户界面**
   - 响应式布局
   - 暗黑/亮色主题
   - 批量操作

4. **部署配置**
   - Docker Compose 编排
   - UV + npm 国内源
   - 自动化安装脚本

### 待开发 ⏳
1. **工作流引擎** (Prefect 集成)
2. **引文网络可视化**
3. **外部 API 集成** (OpenAlex, Semantic Scholar)
4. **用户认证系统**
5. **全文搜索 (Meilisearch)**
6. **PDF 预览和批注**

## 快速开始

```bash
# 一键安装
./scripts/setup.sh

# 或 Docker 部署
docker-compose up -d

# 访问
# 前端: http://localhost:3000
# API: http://localhost:8000
# 文档: http://localhost:8000/docs
```
