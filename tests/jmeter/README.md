# JMeter API Test Suite

本目录包含 Paper Acquisition Skills API 的 JMeter 自动化测试计划。

## 文件说明

- `api_test_plan.jmx` - JMeter 测试计划文件，包含所有 API 端点的测试

## 测试覆盖的 API 端点

### 1. 健康检查
- `GET /health` - 服务健康检查

### 2. Paper CRUD 操作
- `GET /api/v1/papers` - 获取论文列表
- `POST /api/v1/search` - 搜索论文

### 3. Collection 操作
- `GET /api/v1/collections` - 获取收藏夹列表
- `POST /api/v1/collections` - 创建收藏夹
- `PATCH /api/v1/collections/{id}` - 更新收藏夹

### 4. Tag 操作
- `GET /api/v1/tags` - 获取标签列表
- `GET /api/v1/tags?with_counts=true` - 获取标签列表（含论文计数）

### 5. 推荐与筛选
- `GET /api/v1/papers/recommendations` - 获取推荐论文
- `GET /api/v1/search/filters` - 获取搜索筛选选项

### 6. 引用与网络
- `GET /api/v1/papers/{id}/citation` - 获取论文引用
- `GET /api/v1/papers/{id}/citation-network` - 获取引文网络

### 7. 诚信检测
- `POST /api/v1/integrity-check` - 学术诚信检测

### 8. 批量操作
- `POST /api/v1/papers/batch` - 批量操作论文

## 运行测试

### 前置条件
1. 安装 JMeter 5.6+
2. 启动 API 服务器

### 启动 API 服务器

```bash
# 使用 uvicorn 启动
uvicorn paper_acquisition_skills.main:app --host 0.0.0.0 --port 8000

# 或使用 Python
python -m paper_acquisition_skills.main
```

### 运行测试

#### 方法 1: GUI 模式
```bash
# 打开 JMeter GUI
jmeter

# 打开测试计划文件
File -> Open -> tests/jmeter/api_test_plan.jmx

# 运行测试
Run -> Start
```

#### 方法 2: 命令行模式（非 GUI）
```bash
# 运行测试并生成报告
jmeter -n -t tests/jmeter/api_test_plan.jmx -l results.jtl -e -o html-report

# 参数说明:
# -n: 非 GUI 模式
# -t: 测试计划文件
# -l: 结果文件 (JTL)
# -e: 测试结束后生成报告
# -o: 报告输出目录
```

#### 方法 3: 使用自定义配置
```bash
# 修改 BASE_URL 后运行
jmeter -n -t tests/jmeter/api_test_plan.jmx -l results.jtl -JBASE_URL=http://localhost:8080
```

## 查看结果

### JTL 结果文件
```bash
# 使用 JMeter GUI 打开 JTL 文件查看详细结果
jmeter -g results.jtl -o html-report
```

### HTML 报告
测试完成后，在 `html-report` 目录中打开 `index.html` 查看可视化报告。

## 测试配置

- **BASE_URL**: `http://localhost:8000` (可在测试计划中修改)
- **线程数**: 1 (单线程顺序执行)
- **Ramp-up**: 1 秒

## 扩展测试

如需添加更多测试用例：
1. 在 JMeter GUI 中打开 `api_test_plan.jmx`
2. 右键点击 Thread Group -> Add -> Sampler -> HTTP Request
3. 配置请求并添加断言
4. 保存测试计划

## 注意事项

1. 部分测试需要服务器中存在数据（如论文 ID）
2. 某些测试预期返回 404（如无效 ID 的请求）
3. 批量操作测试可能需要有效的 paper_id

## 故障排除

### 连接被拒绝
- 确认 API 服务器已启动并监听正确端口
- 检查防火墙设置

### 测试失败
- 查看 JMeter 日志
- 使用 GUI 模式调试
- 检查服务器日志
