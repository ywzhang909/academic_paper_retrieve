# Paper Acquisition Skills (PAS)

开源学术文献智能处理平台

## 快速开始

### 环境要求
- Python 3.12+
- Node.js 20+
- PostgreSQL 15+
- Meilisearch 1.10+
- Redis 7+

### 安装依赖

```bash
# 后端
pip install -e ".[dev]"

# 前端
cd frontend
npm install
```

### 启动服务

```bash
# 启动数据库和搜索服务
docker-compose up -d postgres meilisearch redis

# 后端
uvicorn paper_acquisition_skills.main:app --reload

# 前端
cd frontend
npm run dev
```

## 项目结构

```
paper-acquisition-skills/
├── backend/                   # 后端API服务
│   ├── paper_acquisition_skills/   # 主包
│   │   ├── api/              # API路由
│   │   ├── core/             # 核心配置
│   │   ├── models/           # 数据模型
│   │   ├── services/         # 业务服务
│   │   ├── skills/           # 技能模块
│   │   └── db/               # 数据库
│   └── tests/                # 测试
│
├── frontend/                  # 前端Web应用
│   ├── src/
│   │   ├── components/       # 组件
│   │   ├── pages/            # 页面
│   │   ├── stores/           # 状态管理
│   │   └── api/              # API客户端
│   └── package.json
│
└── docker-compose.yml         # 基础设施
```

## 功能模块

- **Metadata**: PDF元数据提取
- **Search**: 智能文献检索
- **Manage**: 文献库管理
- **Citation**: 引文网络分析
- **Workflow**: 自动化工作流

## License

MIT License
