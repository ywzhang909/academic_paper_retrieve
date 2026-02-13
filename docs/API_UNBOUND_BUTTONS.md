# 未绑定后端接口的按钮及API开发计划

本文档列出了前端页面中尚未绑定后端API接口的按钮组件，以及对应的后端接口开发计划。

## 一、未绑定后端接口的按钮列表

### 1. Dashboard 页面

| 按钮名称 | 功能描述 | 优先级 | 建议API接口 |
|---------|---------|--------|------------|
| 新建项目 | 创建一个新的研究项目/收藏夹 | 高 | POST /api/v1/collections |
| 查看全部 | 查看所有最近项目 | 中 | GET /api/v1/collections?sort_by=updated |
| 更多推荐 | 查看更多推荐文献 | 中 | GET /api/v1/papers/recommendations |
| 上传PDF解析 | 上传并解析PDF文件 | 高 | 已实现: POST /api/v1/upload |
| 智能检索 | 跳转到智能检索页面 | 低 | 前端路由跳转 |
| 引文分析 | 进行文献引文网络分析 | 中 | GET /api/v1/papers/{id}/citations |
| 诚信检测 | 检测论文的学术诚信 | 低 | POST /api/v1/papers/{id}/integrity-check |

### 2. Collections 页面

| 按钮名称 | 功能描述 | 优先级 | 建议API接口 |
|---------|---------|--------|------------|
| 新建收藏夹 | 创建新的收藏夹 | 高 | 已实现: POST /api/v1/collections |
| 搜索收藏夹 | 搜索收藏夹内容 | 中 | GET /api/v1/collections?search=xxx |
| 展开/收起 | 展开或收起子收藏夹 | 低 | 前端状态管理 |
| 更多操作(MoreVertical) | 收藏夹更多操作菜单 | 中 | 需要根据操作类型实现 |

### 3. Library 页面

| 按钮名称 | 功能描述 | 优先级 | 建议API接口 |
|---------|---------|--------|------------|
| 上传PDF | 上传PDF文件到文献库 | 高 | 已实现: POST /api/v1/upload |
| 筛选 | 筛选文献列表 | 中 | 已实现: GET /api/v1/papers (支持筛选参数) |
| 视图切换 | 列表/网格视图切换 | 低 | 前端状态管理 |
| 添加标签 | 为选中文献添加标签 | 中 | 已实现: POST /api/v1/papers/{id}/tags/{tag_id} |
| 导出 | 导出选中的文献 | 中 | GET /api/v1/papers/export |
| 删除 | 删除选中的文献 | 高 | 已实现: DELETE /api/v1/papers/{id} |
| 上一页/下一页 | 分页导航 | 中 | 已实现: GET /api/v1/papers (分页参数) |

### 4. Search 页面

| 按钮名称 | 功能描述 | 优先级 | 建议API接口 |
|---------|---------|--------|------------|
| 简单搜索/语义搜索 | 切换搜索模式 | 低 | 前端状态管理 |
| 搜索按钮 | 执行搜索 | 高 | 已实现: POST /api/v1/search |
| 清除标签 | 清除已选筛选标签 | 低 | 前端状态管理 |
| 筛选条件 | 时间范围、期刊等级等筛选 | 中 | 已实现: POST /api/v1/search (filters参数) |
| 排序选项 | 按相关度/时间/引用排序 | 中 | 已实现: POST /api/v1/search (sort_by参数) |
| 加入文献库 | 将搜索结果添加到收藏夹 | 高 | 已实现: POST /api/v1/collections/{id}/papers |
| 引用 | 生成引用信息 | 中 | GET /api/v1/papers/{id}/citation |

### 5. PaperDetail 页面

| 按钮名称 | 功能描述 | 优先级 | 建议API接口 |
|---------|---------|--------|------------|
| 返回文献库 | 返回文献库列表 | 低 | 前端路由跳转 |
| 收藏 | 收藏/取消收藏论文 | 高 | POST /api/v1/collections/{id}/papers |
| 分享 | 分享论文链接 | 低 | 前端分享功能 |
| 下载PDF | 下载论文PDF文件 | 高 | GET /api/v1/papers/{id}/download |
| 查看完整网络 | 查看完整引文网络 | 中 | GET /api/v1/papers/{id}/citation-network |
| 导出引用(BibTeX/RIS/EndNote) | 导出不同格式的引用 | 中 | GET /api/v1/papers/{id}/citation?format=xxx |

---

## 二、需要新增的API接口详细设计

### 1. 项目/收藏夹相关

#### 1.1 获取推荐项目
```http
GET /api/v1/collections/recommendations
```
- **功能**: 获取推荐的项目/收藏夹
- **参数**: 
  - `limit`: 返回数量限制
- **响应**: Collection数组

#### 1.2 更新收藏夹
```http
PATCH /api/v1/collections/{collection_id}
```
- **功能**: 更新收藏夹信息（名称、描述等）
- **请求体**: `{ "name": "新名称", "description": "新描述" }`
- **响应**: Collection对象

#### 1.3 删除收藏夹
```http
DELETE /api/v1/collections/{collection_id}
```
- **功能**: 删除收藏夹
- **响应**: `{ "success": true }`

---

### 2. 论文相关

#### 2.1 获取推荐论文
```http
GET /api/v1/papers/recommendations
```
- **功能**: 获取推荐论文列表
- **参数**:
  - `limit`: 返回数量限制
  - `collection_id`: 基于某个收藏夹推荐
- **响应**: Paper数组

#### 2.2 下载论文PDF
```http
GET /api/v1/papers/{paper_id}/download
```
- **功能**: 下载论文PDF文件
- **响应**: 二进制文件流

#### 2.3 获取论文引文网络
```http
GET /api/v1/papers/{paper_id}/citation-network
```
- **功能**: 获取论文的引文网络数据
- **参数**:
  - `depth`: 追溯深度（默认1）
- **响应**: 包含引用和被引的论文网络数据

#### 2.4 获取论文引用格式
```http
GET /api/v1/papers/{paper_id}/citation
```
- **功能**: 获取论文的引用信息
- **参数**:
  - `format`: 引用格式 (bibtex/ris/endnote/plain)
- **响应**: 相应格式的引用文本

#### 2.5 批量操作论文
```http
POST /api/v1/papers/batch
```
- **功能**: 批量操作论文（添加标签、移入收藏夹、删除等）
- **请求体**: 
```json
{
  "action": "add_tags|remove_tags|add_to_collection|remove_from_collection|delete",
  "paper_ids": ["uuid1", "uuid2"],
  "tag_ids": ["uuid3"],
  "collection_id": "uuid4"
}
```
- **响应**: 操作结果

---

### 3. 标签相关

#### 3.1 更新标签
```http
PATCH /api/v1/tags/{tag_id}
```
- **功能**: 更新标签信息
- **请求体**: `{ "name": "新名称", "color": "#xxx" }`
- **响应**: Tag对象

#### 3.2 删除标签
```http
DELETE /api/v1/tags/{tag_id}
```
- **功能**: 删除标签
- **响应**: `{ "success": true }`

#### 3.3 获取所有标签（带统计）
```http
GET /api/v1/tags?with_counts=true
```
- **功能**: 获取所有标签及每个标签下的论文数量
- **响应**: Tag数组（包含paper_count字段）

---

### 4. 搜索相关

#### 4.1 学术诚信检测
```http
POST /api/v1/integrity-check
```
- **功能**: 对论文进行学术诚信检测
- **请求体**: `{ "paper_id": "uuid" }` 或 `{ "text": "待检测文本" }`
- **响应**: 检测结果（相似度、可能存在的问题等）

#### 4.2 获取筛选选项
```http
GET /api/v1/search/filters
```
- **功能**: 获取可用的搜索筛选选项
- **响应**: 包含年份范围、期刊类型、学科分类等筛选选项

---

### 5. 用户相关（后续扩展）

#### 5.1 用户登录/注册
```http
POST /api/v1/auth/login
POST /api/v1/auth/register
```

#### 5.2 用户偏好设置
```http
GET /api/v1/users/me/preferences
PATCH /api/v1/users/me/preferences
```

---

## 三、开发优先级建议

### 第一优先级（MVP必备）
1. POST /api/v1/collections - 新建收藏夹 ✅ 已存在
2. POST /api/v1/upload - 上传PDF ✅ 已存在
3. POST /api/v1/search - 搜索论文 ✅ 已存在
4. GET /api/v1/papers - 获取论文列表 ✅ 已存在
5. GET /api/v1/collections - 获取收藏夹 ✅ 已存在

### 第二优先级（完善功能）
1. PATCH /api/v1/collections/{id} - 更新收藏夹
2. DELETE /api/v1/collections/{id} - 删除收藏夹
3. GET /api/v1/papers/recommendations - 推荐论文
4. GET /api/v1/papers/{id}/download - 下载PDF
5. GET /api/v1/papers/{id}/citation - 获取引用

### 第三优先级（增强功能）
1. GET /api/v1/papers/{id}/citation-network - 引文网络
2. POST /api/v1/papers/batch - 批量操作
3. GET /api/v1/tags?with_counts - 带计数的标签
4. GET /api/v1/search/filters - 筛选选项

### 第四优先级（高级功能）
1. POST /api/v1/integrity-check - 诚信检测
2. 用户认证系统
3. 用户偏好设置

---

## 四、当前已实现的API接口汇总

| 接口路径 | 方法 | 功能 | 前端绑定情况 |
|---------|------|------|-------------|
| /api/v1/papers | GET | 获取论文列表 | ✅ Library页面 |
| /api/v1/papers/{id} | GET | 获取论文详情 | ✅ PaperDetail页面 |
| /api/v1/papers/{id} | PATCH | 更新论文 | ✅ 笔记保存 |
| /api/v1/papers/{id} | DELETE | 删除论文 | ✅ Library删除 |
| /api/v1/upload | POST | 上传PDF | ✅ Dashboard/Library |
| /api/v1/search | POST | 搜索论文 | ✅ Search页面 |
| /api/v1/search/suggestions | GET | 搜索建议 | ❌ 未绑定 |
| /api/v1/tags | GET | 获取标签 | ✅ Library |
| /api/v1/tags | POST | 创建标签 | ❌ 未绑定 |
| /api/v1/papers/{id}/tags/{tag_id} | POST | 添加标签 | ❌ 未绑定 |
| /api/v1/papers/{id}/tags/{tag_id} | DELETE | 移除标签 | ❌ 未绑定 |
| /api/v1/collections | GET | 获取收藏夹 | ✅ Collections |
| /api/v1/collections | POST | 创建收藏夹 | ✅ Collections |
| /api/v1/collections/{id}/papers/{paper_id} | POST | 添加到收藏夹 | ✅ Search |
| /api/v1/collections/{id}/papers/{paper_id} | DELETE | 从收藏夹移除 | ❌ 未绑定 |

---

*本文档最后更新于: 2026-02-13*
