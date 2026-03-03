# 综合示例快速开始

## 5 分钟快速上手

### 1. 安装依赖 (2 分钟)

```bash
# 安装 Playwright
pip install playwright
python -m playwright install chromium

# 安装 spaCy
pip install spacy
python -m spacy download en_core_web_sm
```

### 2. 运行测试 (1 分钟)

```bash
python examples/integrated/test_integration.py
```

**预期输出**:
```
✅ 所有测试通过！(3/3)
```

### 3. 运行第一个示例 (2 分钟)

```bash
python examples/integrated/web_knowledge_extractor.py
```

**你会看到**:
- 浏览器自动打开并访问网页
- 提取页面内容
- 构建知识图谱
- 显示统计信息

## 示例选择

### 场景 1: 我想从网页提取知识

```bash
python examples/integrated/web_knowledge_extractor.py
```

**适合**:
- 文档网站
- 维基百科
- 技术博客

### 场景 2: 我想分析新闻

```bash
python examples/integrated/news_knowledge_graph.py
```

**适合**:
- 新闻网站
- 博客文章
- 社交媒体

### 场景 3: 我想研究公司

```bash
python examples/integrated/company_research.py
```

**适合**:
- 公司网站
- 产品页面
- 关于页面

## 自定义示例

### 修改目标 URL

打开任意示例文件，找到 URL 列表：

```python
urls = [
    "https://example.com",
    "https://your-site.com",  # 添加你的 URL
]
```

### 调整提取内容

修改选择器以匹配目标网站：

```python
selectors = [
    "article",           # 文章
    ".content",          # 内容区域
    "#main",             # 主要内容
    "your-selector",     # 你的选择器
]
```

## 查看结果

### 1. 查看导出的知识图谱

```bash
# 使用文本编辑器打开
notepad data/web_knowledge_export.json

# 或使用 Python
python -m json.tool data/web_knowledge_export.json
```

### 2. 查看截图

```bash
# 截图保存在
data/screenshots/
```

### 3. 使用 API 查询

```bash
# 启动 API 服务器
python -m aios.knowledge_graph.api.server

# 访问
http://localhost:8000/docs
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

- 检查网站是否可访问
- 尝试不同的选择器
- 查看浏览器开发者工具

### 问题 4: 提取的实体太少

- 增加文本长度限制
- 使用更大的 spaCy 模型
- 调整置信度阈值

## 下一步

1. ✅ 运行所有 3 个示例
2. ✅ 修改 URL 为你感兴趣的网站
3. ✅ 查看导出的知识图谱
4. ✅ 使用 API 进行高级查询
5. ✅ 实现自己的示例

## 获取帮助

- 📖 查看 [完整文档](README.md)
- 💬 查看 [完成总结](COMPLETION_SUMMARY.md)
- 🐛 报告问题: GitHub Issues

---

**版本**: 1.0  
**更新日期**: 2026-02-28

**开始探索吧！** 🚀
