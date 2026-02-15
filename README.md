  以下是添加前端设计描述后的开源软件README文档：

---

# Paper Acquisition Skills (PAS)

[![License: MIT](./assets/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](./assets/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Version](./assets/version-1.1.0-green.svg)](https://github.com/academic-platform/pas/releases)
[![React](https://img.shields.io/badge/React-18.2-61DAFB?logo=react)](https://reactjs.org/)
[![TypeScript](./assets/TypeScript-5.svg)](https://www.typescriptlang.org/)

> 面向科研人员的一站式智能文献获取与管理工具集

[English](README_EN.md) | 简体中文 | [文档](https://docs.pas.academic.org) | [演示](https://demo.pas.academic.org) | [前端设计](https://www.figma.com/file/pas-design-system)

---

## 简介

Paper Acquisition Skills (PAS) 是一个开源的学术文献智能处理工具集，包含完整的后端API服务与现代化Web前端界面，旨在帮助科研人员高效完成从文献发现、获取、管理到深度分析的全流程工作。项目采用前后端分离架构，后端提供模块化技能API，前端提供直观的可视化交互界面。

**核心设计理念**
- 🔍 **智能发现**：超越关键词匹配，理解研究意图的语义搜索
- 🔗 **知识关联**：基于引文网络构建领域知识图谱
- 🤖 **自动化**：从PDF解析到综述生成，减少重复劳动
- 🔒 **合规优先**：严格遵守学术出版规范与开放获取政策
- 🎨 **专业体验**：学术场景专用的界面设计，高效专注

---

## 功能特性

### 后端技能模块

| 技能模块        | 功能描述                            | 状态   | 备注                          |
| --------------- | ----------------------------------- | ------ | ----------------------------- |
| `pas-metadata`  | PDF元数据提取（DOI/标题/作者/摘要） | 🟢部分实现 | 基本提取功能，已可使用        |
| `pas-citation`  | 引文网络构建（前向/后向引用分析）   | 🔴未实现 | 计划功能                      |
| `pas-discover`  | 智能论文推荐（自然语言语义搜索）    | 🟡框架 | 基础搜索已实现，语义搜索TODO   |
| `pas-download`  | PDF全文获取（多源聚合下载）         | 🔴未实现 | 计划功能                      |
| `pas-manage`    | 智能文献管理（去重/分类/标签）      | 🟢部分实现 | CRUD已完成，去重/分类TODO     |
| `pas-trends`    | 研究趋势洞察（热点识别/演进预测）   | 🔴未实现 | 计划功能                      |
| `pas-profile`   | 作者与机构画像（学术影响力分析）    | 🔴未实现 | 计划功能                      |
| `pas-venue`     | 期刊会议选投（智能推荐/录用预测）   | 🔴未实现 | 计划功能                      |
| `pas-parse`     | 全文深度解析（方法/结果/数据提取）  | 🟡框架 | 仅基本文本提取，深度解析TODO  |
| `pas-integrity` | 科研诚信检测（抄袭/篡改/异常识别）  | 🔴未实现 | 计划功能                      |

### 前端界面模块

| 界面模块            | 功能描述               | 技术栈                         |
| ------------------- | ---------------------- | ------------------------------ |
| `pas-web`           | 主Web应用（React SPA） | React 18 + TypeScript + Vite   |
| `pas-components`    | 共享UI组件库           | Storybook + Radix UI           |
| `pas-visualization` | 学术可视化组件         | D3.js + ECharts + Cytoscape.js |
| `pas-mobile`        | 移动端适配             | PWA + Responsive Design        |

---

## 后端技术栈

* fastapi
* fastapi-mpc
* openai

## 实现状态详情

### 🟢 已实现功能（可用）

| 模块 | 文件 | 功能 |
|------|------|------|
| `pas-metadata` | `skills/metadata_extractor.py` | PDF元数据提取（标题、作者、DOI、摘要、关键词）、全文提取 |
| `pas-manage` | `services/paper_service.py`, `api/routes/papers.py` | 论文CRUD、标签管理、收藏夹管理、文件上传 |
| 数据库层 | `models/paper.py`, `db/session.py` | PostgreSQL + SQLAlchemy 异步ORM |
| **外部数据源** | `datasources/` | 插件化数据源抽象层，支持扩展 |
| **数据源-OpenAlex** | `datasources/openalex.py` | 学术图谱API、元数据、引用、搜索 |
| **数据源-Semantic Scholar** | `datasources/semantic_scholar.py` | 学术搜索引擎、引用网络 |
| **数据源-Unpaywall** | `datasources/unpaywall.py` | 开放获取状态查询、PDF下载 |
| **数据源-arXiv** | `datasources/arxiv.py` | 预印本搜索与元数据 |
| **引文服务** | `services/citation_service.py`, `api/routes/citations.py` | 引文网络构建、统计、前向/后向引用 |
| **下载服务** | `services/download_service.py`, `api/routes/downloads.py` | PDF下载、批量下载、OA状态查询 |
| **搜索服务** | `services/search_service.py`, `api/routes/search.py`, `api/routes/external.py` | 语义搜索、外部数据库聚合搜索 |
| **后台任务** | `tasks/prefect_tasks.py` | Prefect工作流任务定义 |

### 🟡 框架/TODO 功能

| 模块 | 文件 | 状态 |
|------|------|------|
| `pas-discover` | `services/paper_service.py:search()` | 基础搜索已实现（数据库LIKE），语义搜索TODO（已集成数据源） |
| `pas-parse` | `skills/metadata_extractor.py:extract_full_text()` | 仅基本文本提取，无结构化解析 |
| 搜索建议 | `api/routes/search.py:search_suggestions()` | 返回空数组，待实现 |
| 后台任务 | `services/paper_service.py:upload_pdf()` | 已集成Prefect，可配置使用 |

### 🔴 未实现功能（计划中）

| 模块 | 功能描述 |
|------|----------|
| `pas-trends` | 研究趋势洞察（热点识别/演进预测） |
| `pas-profile` | 作者与机构画像（学术影响力分析） - 可通过OpenAlex数据源部分实现 |
| `pas-venue` | 期刊会议选投（智能推荐/录用预测） |
| `pas-integrity` | 科研诚信检测（抄袭/篡改/异常识别） |

---

## 快速开始

### 后端安装

```bash
# 使用uv安装（推荐）
uv sync

# 使用pip安装
pip install paper-acquisition-skills

# 或从源码安装
git clone https://github.com/academic-platform/pas.git
cd pas/backend
pip install -e .
```

### 前端安装

```bash
# 进入前端目录
cd pas/frontend/pas-web

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build
```

### Docker一键部署

```bash
# 克隆仓库
git clone https://github.com/academic-platform/pas.git
cd pas

# 启动完整服务（后端+前端+数据库）
docker-compose up -d

# 访问 http://localhost:3000
```

---

## 前端设计系统

### 设计原则

PAS前端设计遵循**学术专业主义**美学，强调信息密度、可读性与操作效率的平衡。

| 原则         | 说明                           | 实现方式                         |
| ------------ | ------------------------------ | -------------------------------- |
| **信息优先** | 学术内容为核心，界面不喧宾夺主 | 大量留白、清晰层级、弱化装饰     |
| **高效专注** | 减少认知负荷，支持深度工作流   | 快捷键支持、批量操作、上下文保持 |
| **可信专业** | 传递学术严谨性与技术可靠性     | 精确对齐、一致间距、状态明确     |
| **响应包容** | 适配不同设备与使用场景         | 响应式布局、离线能力、性能优化   |

### 色彩系统

```typescript
// tailwind.config.ts
export const colors = {
  // 主色：学术深蓝，传递专业与信任
  primary: {
    50: '#f0f4f8',
    100: '#d9e2ec',
    200: '#bcccdc',
    300: '#9fb3c8',
    400: '#829ab1',
    500: '#627d98',
    600: '#486581',
    700: '#334e68',  // 默认
    800: '#243b53',
    900: '#102a43',
  },
  
  // 辅助色：青绿，代表增长与洞察
  secondary: {
    50: '#e6fcf5',
    100: '#c3fae8',
    200: '#96f7d6',
    300: '#63e6be',
    400: '#38d9a9',
    500: '#20c997',
    600: '#12b886',
    700: '#0ca678',  // 默认
    800: '#099268',
    900: '#087f5b',
  },
  
  // 强调色：珊瑚橙，用于关键操作与警示
  accent: {
    50: '#fff0f0',
    100: '#ffe3e3',
    200: '#ffc9c9',
    300: '#ffa8a8',
    400: '#ff8787',
    500: '#ff6b6b',
    600: '#fa5252',
    700: '#f03e3e',  // 默认
    800: '#e03131',
    900: '#c92a2a',
  },
  
  // 中性色：学术灰，用于文本与背景
  neutral: {
    50: '#f8f9fa',  // 页面背景
    100: '#f1f3f5',  // 卡片背景
    200: '#e9ecef',  // 分隔线
    300: '#dee2e6',
    400: '#ced4da',
    500: '#adb5bd',
    600: '#868e96',  // 次要文本
    700: '#495057',  // 正文文本
    800: '#343a40',  // 标题文本
    900: '#212529',  // 强调文本
  },
  
  // 语义色：状态反馈
  semantic: {
    success: '#40c057',  // 成功/通过
    warning: '#fcc419',  // 警告/待审
    error: '#fa5252',    // 错误/高风险
    info: '#228be6',     // 信息/提示
    processing: '#7950f2', // 处理中/进行中
  }
}
```

### 字体系统

```typescript
// 字体配置
export const typography = {
  // 标题字体：现代衬线体，传递学术传统
  heading: {
    fontFamily: '"Source Serif 4", "Noto Serif SC", Georgia, serif',
    weights: [400, 500, 600, 700],
  },
  
  // 正文字体：无衬线体，保证屏幕可读性
  body: {
    fontFamily: '"Inter", "Noto Sans SC", -apple-system, sans-serif',
    weights: [400, 500, 600],
  },
  
  // 等宽字体：代码与数据展示
  mono: {
    fontFamily: '"JetBrains Mono", "Fira Code", monospace',
  },
  
  // 字号层级
  sizes: {
    xs: '0.75rem',    // 12px - 辅助说明
    sm: '0.875rem',   // 14px - 次要文本
    base: '1rem',     // 16px - 正文
    lg: '1.125rem',   // 18px - 小标题
    xl: '1.25rem',    // 20px - 卡片标题
    '2xl': '1.5rem',  // 24px - 页面标题
    '3xl': '1.875rem',// 30px - 模块标题
    '4xl': '2.25rem', // 36px - 突出显示
  }
}
```

### 布局系统

**网格系统**：12列响应式网格

```typescript
// 断点配置
export const breakpoints = {
  sm: '640px',   // 手机横屏
  md: '768px',   // 平板
  lg: '1024px',  // 小型桌面
  xl: '1280px',  // 标准桌面（主要设计目标）
  '2xl': '1536px', // 大屏桌面
}

// 间距系统（基于4px网格）
export const spacing = {
  0: '0',
  1: '0.25rem',   // 4px
  2: '0.5rem',    // 8px
  3: '0.75rem',   // 12px
  4: '1rem',      // 16px
  5: '1.25rem',   // 20px
  6: '1.5rem',    // 24px
  8: '2rem',      // 32px
  10: '2.5rem',   // 40px
  12: '3rem',     // 48px
  16: '4rem',     // 64px
  20: '5rem',     // 80px
  24: '6rem',     // 96px
}
```

**页面结构**：

```
┌─────────────────────────────────────────┐
│  TopBar (固定, 56px)                     │
│  [Logo] [全局搜索] [快捷操作] [用户菜单]    │
├─────────────────────────────────────────┤
│  Sidebar (固定, 240px)    │  Main Content │
│  [导航菜单]               │  [面包屑]      │
│  [技能快捷入口]            │               │
│  [最近项目]               │  [页面内容区]   │
│  [存储空间]               │               │
│                          │               │
├──────────────────────────┤               │
│  [帮助与反馈]             │               │
└──────────────────────────┴───────────────┘
```

### 组件规范

#### 核心组件

**PaperCard 文献卡片**

```typescript
interface PaperCardProps {
  paper: {
    title: string;
    authors: string[];
    year: number;
    venue: string;
    doi?: string;
    abstract?: string;
    tags?: string[];
    relevanceScore?: number;
    pdfUrl?: string;
  };
  variant: 'compact' | 'standard' | 'detailed';
  actions?: ('save' | 'cite' | 'download' | 'analyze')[];
  onAction?: (action: string, paper: Paper) => void;
}
```

设计要点：
- 紧凑模式：仅显示标题、第一作者、年份，高度72px
- 标准模式：增加摘要前3行、标签，高度160px
- 详细模式：完整摘要、作者机构、引用统计、操作按钮，高度自适应
- 悬停效果：轻微阴影提升，显示快捷操作按钮
- 选中状态：左侧4px主色边框，背景色变化

**CitationGraph 引文网络图**

```typescript
interface CitationGraphProps {
  data: GraphData;
  layout: 'force' | 'hierarchical' | 'timeline';
  nodeSizeBy: 'citations' | 'relevance' | 'uniform';
  colorBy: 'year' | 'community' | 'relevance';
  onNodeClick?: (node: Node) => void;
  onNodeHover?: (node: Node | null) => void;
}
```

设计要点：
- 默认力导向布局，支持层次与时间线切换
- 节点大小映射被引频次，颜色映射发表年份
- 选中节点高亮，关联边高亮，其他淡化
- 右侧悬浮信息面板，显示节点详情
- 支持框选、缩放、拖拽、全屏

**SearchPanel 搜索面板**

```typescript
interface SearchPanelProps {
  mode: 'simple' | 'advanced' | 'semantic';
  initialQuery?: string;
  filters?: FilterConfig;
  onSearch: (params: SearchParams) => void;
  suggestions?: string[];
}
```

设计要点：
- 简单模式：单一搜索框，支持自然语言输入
- 高级模式：字段组合（标题/作者/摘要/年份/期刊）
- 语义模式：大输入框，支持长文本描述，实时显示理解标签
- 搜索建议：基于历史与热词的自动补全
- 结果预览：输入时显示相关实体建议

#### 交互模式

**批量操作模式**

```
[选择状态激活]
  ↓
顶部出现浮动工具栏
┌─────────────────────────────────────────┐
│ [已选择 12 项]  [全选]  [取消]           │
│ [下载] [添加标签] [导出] [删除] [更多...] │
└─────────────────────────────────────────┘
  ↓
点击空白处或按ESC退出选择模式
```

**Workflow可视化**

```typescript
interface WorkflowVisualizerProps {
  workflow: WorkflowDefinition;
  executionStatus?: ExecutionStatus;
  onStepClick?: (step: Step) => void;
  onStepRetry?: (step: Step) => void;
}
```

- 横向流程图，节点表示技能步骤
- 状态颜色：等待(灰)→运行(紫)→成功(绿)→失败(红)
- 点击节点展开详情：输入输出、日志、耗时
- 支持拖拽调整步骤顺序（编辑模式）

### 页面设计

#### 首页 Dashboard

```
┌─────────────────────────────────────────────────────────┐
│  欢迎回来，[用户名]          [快速上传] [新建Workflow] [搜索] │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  最近项目    │  │  推荐文献    │  │  领域趋势    │    │
│  │  [项目列表]  │  │  [PaperCard]│  │  [迷你图表]  │    │
│  │             │  │  [PaperCard]│  │             │    │
│  │             │  │  [PaperCard]│  │             │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐ │
│  │  快捷操作                                        │ │
│  │  [上传PDF解析] [智能检索] [引文分析] [趋势洞察] [诚信检测] │
│  └─────────────────────────────────────────────────┘ │
│                                                         │
│  ┌─────────────────────────────────────────────────┐ │
│  │  使用统计                                        │ │
│  │  [本周获取文献: 24] [分析网络: 3] [生成报告: 1]   │ │
│  └─────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

#### 文献库管理页

```
┌─────────────────────────────────────────────────────────┐
│  我的文献库                    [新建文件夹] [导入] [排序]  │
├─────────────────────────────────────────────────────────┤
│  文件夹树 (左侧边栏)          │  文献列表 (主区域)      │
│  ├── 全部文献 (1,240)         │  ┌─────────────────┐   │
│  ├── 未分类 (45)              │  │ [批量操作工具栏]  │   │
│  ├── 项目A (128)              │  └─────────────────┘   │
│  │   ├── 初筛 (89)           │  ┌─────────────────┐   │
│  │   └── 精读 (39)           │  │ [PaperCard]      │   │
│  ├── 项目B (256)              │  │ [PaperCard]      │   │
│  └── 标签视图                 │  │ [PaperCard]      │   │
│      ├── 机器学习 (89)        │  │ ...              │   │
│      └── 实验方法 (45)        │  └─────────────────┘   │
│                               │  [分页/无限滚动]       │
└───────────────────────────────┴───────────────────────┘
```

#### 引文网络分析页

```
┌─────────────────────────────────────────────────────────┐
│  引文网络分析: [论文标题]        [返回] [导出] [分享]    │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐  ┌───────────┐ │
│  │                                     │  │ 节点详情  │ │
│  │      [Cytoscape.js 网络图]           │  │ [选中节点]│ │
│  │                                     │  │ - 标题    │ │
│  │   • 支持缩放/拖拽/框选              │  │ - 作者    │ │
│  │   • 节点大小=被引频次               │  │ - 年份    │ │
│  │   • 颜色=发表年份                   │  │ - 被引数  │ │
│  │   • 边粗细=共被引强度               │  │ - 操作按钮│ │
│  │                                     │  └───────────┘ │
│  │                                     │  ┌───────────┐ │
│  │                                     │  │ 网络统计  │ │
│  │                                     │  │ - 节点数  │ │
│  │                                     │  │ - 边数    │ │
│  │                                     │  │ - 密度    │ │
│  │                                     │  │ - 中心性  │ │
│  └─────────────────────────────────────┘  └───────────┘ │
│  ┌─────────────────────────────────────────────────────┐ │
│  │ 控制面板: [布局方式] [节点大小] [颜色映射] [过滤条件]  │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

#### 智能检索页

```
┌─────────────────────────────────────────────────────────┐
│  智能文献检索                                              │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────┐ │
│  │  描述你的研究需求...                                  │ │
│  │  例如："寻找使用图神经网络预测非线性光学材料性能的研究"   │ │
│  │                                                     │ │
│  │  [理解标签: 图神经网络] [非线性光学] [材料预测] [×清除]   │
│  └─────────────────────────────────────────────────────┘ │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ 时间范围  │ │ 期刊等级  │ │ 研究方法  │ │ 开放获取  │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
│                                                         │
│  找到 128 篇相关文献（耗时 1.2s）                         │
│  排序: [相关度▼] [时间] [被引数] [期刊影响]                 │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ [PaperCard - detailed] 相关度: 0.94              │   │
│  │ 匹配理由: 该研究采用SchNet架构预测材料光学性质，与你...  │   │
│  └─────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────┐   │
│  │ [PaperCard - detailed] 相关度: 0.89              │   │
│  │ 匹配理由: 使用CGCNN结合DFT计算，特征工程策略详细...     │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### 技术实现

#### 前端架构

```
pas-web/
├── public/                 # 静态资源
├── src/
│   ├── components/         # 业务组件
│   │   ├── common/        # 通用组件（Button, Input, Card）
│   │   ├── paper/         # 文献相关（PaperCard, PaperList）
│   │   ├── graph/         # 可视化（CitationGraph, TrendChart）
│   │   ├── search/        # 搜索相关（SearchPanel, FilterBar）
│   │   └── workflow/      # 流程相关（WorkflowEditor, StepNode）
│   ├── hooks/             # 自定义Hooks
│   ├── stores/            # 状态管理（Zustand）
│   ├── services/          # API服务层
│   ├── utils/             # 工具函数
│   ├── styles/            # 全局样式
│   ├── types/             # TypeScript类型定义
│   └── App.tsx            # 应用入口
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.ts      # 设计系统配置
```

#### 关键技术栈

| 类别   | 技术                     | 用途           |
| ------ | ------------------------ | -------------- |
| 框架   | React 18                 | UI组件化       |
| 语言   | TypeScript 5             | 类型安全       |
| 构建   | Vite                     | 快速开发构建   |
| 样式   | Tailwind CSS             | 原子化样式     |
| 组件   | Radix UI                 | 无障碍基础组件 |
| 状态   | Zustand                  | 轻量状态管理   |
| 路由   | React Router 6           | 单页路由       |
| 查询   | TanStack Query           | 服务端状态管理 |
| 图表   | D3.js + ECharts          | 数据可视化     |
| 网络图 | Cytoscape.js             | 引文网络展示   |
| 表格   | TanStack Table           | 高性能表格     |
| 虚拟   | react-window             | 长列表优化     |
| 测试   | Vitest + Testing Library | 单元测试       |
| 文档   | Storybook                | 组件文档       |

#### 性能优化

- **代码分割**：按路由懒加载，首屏<200KB
- **虚拟滚动**：文献列表万级数据流畅滚动
- **数据缓存**：TanStack Query自动缓存与失效
- **图表优化**：Web Worker处理复杂网络布局计算
- **图片懒加载**：PDF预览缩略图渐进加载

---

## 后端设计

### 架构设计

```
┌─────────────────────────────────────────┐
│           Workflow Orchestration        │
│         (DAG-based Task Scheduler)        │
├─────────────────────────────────────────┤
│  ┌─────────┐ ┌─────────┐ ┌─────────┐  │
│  │Metadata │ │Citation │ │Discover │  │
│  │Extract  │ │Network  │ │Engine   │  │
│  └────┬────┘ └────┬────┘ └────┬────┘  │
│       └─────────────┴─────────────┘      │
│              Skill Registry              │
├─────────────────────────────────────────┤
│         Data Abstraction Layer           │
│    (Multi-source Academic Database)      │
├─────────────────────────────────────────┤
│  OpenAlex │ Semantic Scholar │ CrossRef │
│  arXiv    │ Unpaywall       │ Web of Sci│
└─────────────────────────────────────────┘
```

### 快速使用

```python
from pas import MetadataExtractor, CitationNetwork, PaperDiscovery

# 1. 提取PDF元数据
extractor = MetadataExtractor()
meta = extractor.extract("paper.pdf")
print(f"Title: {meta.title}, DOI: {meta.doi}")

# 2. 构建引文网络
network = CitationNetwork()
graph = network.build(doi="10.1038/s41586-021-03819-2", direction="both")
graph.save("citation_network.gexf")

# 3. 智能发现相关论文
discover = PaperDiscovery()
papers = discover.search(
    query="machine learning for predicting nonlinear optical properties",
    filters={"year_range": [2020, 2024], "open_access": True},
    top_k=10
)
for p in papers:
    print(f"{p.relevance_score:.2f}: {p.title}")
```

### 命令行工具

```bash
# 提取PDF元数据
pas extract paper.pdf --output result.json

# 下载PDF全文
pas download 10.1038/s41586-021-03819-2 --output ./papers/

# 执行完整Workflow
pas workflow --config workflow.yaml --input seed_paper.pdf
```

---

## Workflow编排

通过YAML配置组合多个技能，实现自动化文献调研：

```yaml
# workflow.yaml
name: literature_review
steps:
  - skill: metadata
    input: ${user_upload}
    output: seed_meta
  
  - skill: citation
    input: ${seed_meta.doi}
    params: {direction: both, depth: 1}
    output: citation_graph
  
  - skill: discover
    input: ${seed_meta.abstract}
    params: {result_count: 20}
    output: related_papers
  
  - skill: download
    input: ${related_papers.dois}
    params: {preferred_source: oa}
    output: pdf_collection
  
  - skill: manage
    input: ${pdf_collection}
    params: {auto_tag: true, deduplicate: true}
    output: organized_library
  
  - skill: trends
    input: ${seed_meta.keywords}
    params: {time_window: 5y}
    output: trend_report

output:
  - ${organized_library}
  - ${trend_report}
```

执行Workflow：

```bash
pas workflow --config workflow.yaml --input ./seed_paper.pdf --output ./review_package/
```

---

## 数据源与合规

### 支持的数据源

| 数据源                                          | 类型         | 访问方式   | 速率限制 |
| ----------------------------------------------- | ------------ | ---------- | -------- |
| [OpenAlex](https://openalex.org)                | 开放学术图谱 | API        | 100k/天  |
| [Semantic Scholar](https://semanticscholar.org) | 学术搜索引擎 | API        | 100/5min |
| [CrossRef](https://crossref.org)                | DOI解析      | API        | 50/秒    |
| [Unpaywall](https://unpaywall.org)              | OA状态查询   | API        | 100k/天  |
| [arXiv](https://arxiv.org)                      | 预印本       | API/OAI    | 合理范围 |
| 机构订阅                                        | 商业数据库   | IP/API密钥 | 依协议   |

### 合规承诺

- ✅ 严格遵守各数据源的`robots.txt`和使用条款
- ✅ 尊重出版商版权，不直接突破付费墙
- ✅ 机构订阅资源仅限授权范围使用
- ✅ 用户数据本地存储，不上传原始PDF至第三方

---

## 配置指南

### 环境变量

```bash
# 必需配置
export OPENALEX_API_KEY="your_key_here"
export SEMANTIC_SCHOLAR_API_KEY="your_key_here"

# 可选配置
export PAS_CACHE_DIR="/path/to/cache"      # 本地缓存路径
export PAS_DOWNLOAD_DIR="/path/to/papers"  # 默认下载路径
export PAS_LOG_LEVEL="INFO"                # 日志级别
```

### 配置文件

`~/.pas/config.yaml`:

```yaml
database:
  cache_enabled: true
  cache_ttl: 86400  # 24小时
  
download:
  preferred_source: oa  # oa / institutional / preprint
  timeout: 30
  retry_times: 3
  
network:
  max_depth: 2
  max_nodes: 500
  
integrity:
  enable_image_check: true
  enable_plagiarism_check: true
```

---

## 开发贡献

### 开发环境搭建

```bash
git clone https://github.com/academic-platform/pas.git
cd pas

# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

# 前端
cd ../frontend/pas-web
npm install
npm run dev  # 启动开发服务器
```

### 测试

```bash
# 后端测试
cd backend
pytest tests/unit -v
pytest tests/integration -v --api-keys
pytest --cov=pas --cov-report=html

# 前端测试
cd frontend/pas-web
npm run test
npm run storybook  # 组件开发环境
```

### 贡献流程

1. Fork本仓库并创建特性分支 (`git checkout -b feature/amazing-feature`)
2. 提交变更 (`git commit -m 'Add amazing feature'`)
3. 推送分支 (`git push origin feature/amazing-feature`)
4. 创建Pull Request

请阅读[CONTRIBUTING.md](CONTRIBUTING.md)了解详细规范。

---

## 路线图

| 版本   | 计划时间 | 主要特性                       |
| ------ | -------- | ------------------------------ |
| v1.2.0 | 2026-03  | 支持多语言文献处理（中/日/德） |
| v1.3.0 | 2026-04  | 集成LLM实现智能摘要与问答      |
| v2.0.0 | 2026-06  | 分布式架构，支持大规模Workflow |
| v2.1.0 | 2026-08  | Web界面与协作功能              |

---

## 社区与支持

- 💬 [Discussions](https://github.com/academic-platform/pas/discussions) - 使用交流与问答
- 🐛 [Issues](https://github.com/academic-platform/pas/issues) - Bug报告与功能建议
- 📧 邮件：dev@pas.academic.org
- 🌐 官网：https://pas.academic.org
- 🎨 [设计资源](https://www.figma.com/file/pas-design-system) - Figma设计文件

---

## 相关项目

- [OpenAlex](https://github.com/ourresearch/openalex-api) - 开放学术图谱
- [Semantic Scholar API](https://github.com/allenai/semantic-scholar) - 学术数据API
- [GROBID](https://github.com/kermitt2/grobid) - PDF文献解析
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF) - PDF处理库

---

## 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

**使用声明**：本工具仅供学术研究使用，用户需自行确保符合所在机构的学术规范与数据使用政策。

---

## 致谢

感谢以下开源项目与数据提供方的支持：

- [OpenAlex](https://openalex.org) 提供开放学术数据基础设施
- [Semantic Scholar](https://semanticscholar.org) 提供高质量学术图谱
- [CrossRef](https://crossref.org) 提供DOI解析服务
- [Unpaywall](https://unpaywall.org) 提供开放获取状态数据

---

<p align="center">
  Made with ❤️ by the academic open source community
</p>