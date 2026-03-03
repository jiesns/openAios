# 网络搜索技能

## 描述

提供网络搜索和网页内容获取功能。支持搜索引擎查询、网页抓取和 HTML 解析。

## 功能

- 网络搜索（使用 DuckDuckGo）
- 获取网页内容
- 解析 HTML 页面
- 提取链接和文本

## 参数

根据操作类型不同，参数有所不同：

### search 操作
- `operation` (str): "search"
- `query` (str): 搜索查询关键词
- `max_results` (int, 可选): 最大结果数，默认 10
- `timeout` (int, 可选): 超时时间（秒），默认 30

### fetch 操作
- `operation` (str): "fetch"
- `url` (str): 要获取的网页 URL
- `timeout` (int, 可选): 超时时间（秒），默认 30

### parse 操作
- `operation` (str): "parse"
- `url` (str): 要解析的网页 URL
- `timeout` (int, 可选): 超时时间（秒），默认 30

## 返回值

根据操作类型返回不同的结果：

### search 返回
- `success` (bool): 是否成功
- `query` (str): 搜索查询
- `results` (list): 搜索结果列表
- `count` (int): 结果数量

### fetch 返回
- `success` (bool): 是否成功
- `url` (str): 网页 URL
- `content` (str): 网页内容
- `size` (int): 内容大小
- `content_type` (str): 内容类型

### parse 返回
- `success` (bool): 是否成功
- `url` (str): 网页 URL
- `title` (str): 页面标题
- `text` (str): 提取的文本内容
- `links` (list): 链接列表

## 使用示例

```python
# 搜索
result = await skill(operation="search", query="Python asyncio")

# 获取网页
result = await skill(operation="fetch", url="https://www.python.org")

# 解析网页
result = await skill(operation="parse", url="https://github.com")
```

## 依赖库

推荐安装以下库以获得最佳体验：

```bash
pip install aiohttp
pip install duckduckgo-search
pip install beautifulsoup4
```

## 安全注意事项

- URL 白名单验证
- 超时控制防止长时间等待
- 内容大小限制
- 仅支持 HTTP/HTTPS 协议
- 建议在受控环境中使用

## 版本

1.0.0

## 作者

AIOS Team
