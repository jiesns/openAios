# 综合示例：浏览器自动化 + 知识图谱

这些示例展示如何结合浏览器自动化和知识图谱系统，创建强大的数据提取和分析工具。

## 示例列表

### 1. 网页知识提取器 (`web_knowledge_extractor.py`)

**功能**:
- 自动抓取网页内容
- 提取实体和关系
- 构建知识图谱
- 分析和查询

**使用场景**:
- 从文档网站提取知识
- 构建领域知识库
- 自动化信息收集

**运行**:
```bash
python examples/integrated/web_knowledge_extractor.py
```

### 2. 新闻知识图谱构建器 (`news_knowledge_graph.py`)

**功能**:
- 抓取新闻列表
- 提取新闻内容
- 构建新闻知识图谱
- 分析新闻中的实体关系

**使用场景**:
- 新闻监控和分析
- 舆情分析
- 事件追踪

**运行**:
```bash
python examples/integrated/news_knowledge_graph.py
```

### 3. 公司研究助手 (`company_research.py`)

**功能**:
- 抓取公司网站信息
- 提取公司相关实体
- 构建公司知识图谱
- 分析公司关系网络
- 使用推理引擎发现隐藏关系

**使用场景**:
- 竞品分析
- 投资研究
- 商业情报

**运行**:
```bash
python examples/integrated/company_research.py
```

## 前置要求

### 1. 安装依赖

```bash
# 安装 Playwright
pip install playwright

# 下载浏览器
python -m playwright install

# 安装 spaCy
pip install spacy

# 下载 spaCy 英文模型
python -m spacy download en_core_web_sm
```

### 2. 验证安装

```bash
# 测试浏览器模块
python examples/test_browser_modules.py

# 测试知识图谱
python -m pytest aios-v2/src/aios/knowledge_graph/tests/ -v
```

## 工作流程

所有示例都遵循相同的工作流程：

```
1. 初始化
   ├── 创建知识图谱管理器
   └── 初始化浏览器技能

2. 数据采集
   ├── 导航到目标网页
   ├── 提取页面内容
   └── 截图保存（可选）

3. 知识提取
   ├── 文本预处理
   ├── 实体识别（NER）
   ├── 关系提取
   └── 添加到知识图谱

4. 知识分析
   ├── 查询实体和关系
   ├── 推理新关系
   ├── 统计分析
   └── 导出结果

5. 清理
   ├── 保存知识图谱
   └── 关闭浏览器
```

## 自定义示例

### 修改目标 URL

```python
# 在示例代码中找到 URL 列表
urls = [
    "https://example.com",
    "https://your-target-site.com",  # 添加你的 URL
]
```

### 调整选择器

```python
# 根据目标网站结构调整选择器
selectors = [
    "article",           # 文章内容
    ".content",          # 内容区域
    "#main-content",     # 主要内容
    "your-selector",     # 你的选择器
]
```

### 过滤实体类型

```python
# 只保留特定类型的实体
from aios.knowledge_graph.core.models import EntityType

persons = kg_manager.get_entities_by_type(EntityType.PERSON)
orgs = kg_manager.get_entities_by_type(EntityType.ORGANIZATION)
```

## 高级用法

### 1. 批量处理

```python
# 处理多个 URL
urls = [
    "https://site1.com",
    "https://site2.com",
    "https://site3.com",
]

for url in urls:
    await extract_knowledge_from_url(url, kg_manager)
```

### 2. 使用推理引擎

```python
from aios.knowledge_graph.inference.inference_engine import InferenceEngine

# 创建推理引擎
inference_engine = InferenceEngine(kg_manager.graph_store)

# 运行推理
inferred_relations = inference_engine.infer_all()

# 应用推理结果
applied = inference_engine.apply_inferences(add_to_graph=True)
```

### 3. 查询和分析

```python
# 查找路径
paths = kg_manager.find_path(entity1_id, entity2_id, max_depth=3)

# 获取邻居
neighbors = kg_manager.get_neighbors(entity_id)

# 统计信息
stats = kg_manager.get_stats()
```

### 4. 导出和可视化

```python
# 导出为 JSON
kg_manager.export_to_file("knowledge_graph.json")

# 使用 API 可视化
# 启动 API 服务器
# python -m aios.knowledge_graph.api.server

# 访问可视化端点
# http://localhost:8000/visualize
```

## 性能优化

### 1. 限制文本长度

```python
# 避免处理过长文本
if len(text_content) > 5000:
    text_content = text_content[:5000]
```

### 2. 批量操作

```python
# 关闭自动保存，批量操作后手动保存
kg_manager = KnowledgeGraphManager(auto_save=False)

# 批量操作
for url in urls:
    await process_url(url)

# 手动保存
kg_manager.save()
```

### 3. 会话复用

```python
# 使用相同的会话 ID 复用浏览器
await browser_skill.navigate(url1, session_id="scraper")
await browser_skill.navigate(url2, session_id="scraper")
```

## 故障排除

### 问题 1: Playwright 未安装

```bash
pip install playwright
python -m playwright install
```

### 问题 2: spaCy 模型未安装

```bash
python -m spacy download en_core_web_sm
```

### 问题 3: 无法提取内容

- 检查选择器是否正确
- 尝试不同的选择器
- 使用浏览器开发者工具检查页面结构

### 问题 4: 提取的实体太少

- 增加文本长度限制
- 使用更大的 spaCy 模型（`en_core_web_lg`）
- 调整置信度阈值

## 输出文件

运行示例后会生成以下文件：

```
data/
├── web_knowledge.db              # 知识图谱数据库
├── web_knowledge_export.json     # 导出的知识图谱
├── news_knowledge.db             # 新闻知识图谱
├── news_knowledge_export.json    # 导出的新闻图谱
├── company_research.db           # 公司研究图谱
├── company_research_export.json  # 导出的公司图谱
└── screenshots/                  # 网页截图
    ├── Example_Company.png
    └── ...
```

## 扩展建议

1. **添加更多数据源**
   - 社交媒体
   - 学术论文
   - 专利数据库

2. **实现增量更新**
   - 定期抓取更新
   - 检测内容变化
   - 更新知识图谱

3. **添加数据验证**
   - 实体去重
   - 关系验证
   - 数据质量检查

4. **实现可视化**
   - Web UI 界面
   - 交互式图谱
   - 数据仪表板

5. **集成 AI 分析**
   - 使用 LLM 提取更复杂的关系
   - 情感分析
   - 主题建模

## 更多资源

- [浏览器自动化文档](../../docs/browser-automation.md)
- [知识图谱文档](../../src/aios/knowledge_graph/README.md)
- [API 文档](../../src/aios/knowledge_graph/api/README.md)

---

**版本**: 1.0  
**更新日期**: 2026-02-28
