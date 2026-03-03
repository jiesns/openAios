# 浏览器自动化文档

## 概述

AIOS v2 的浏览器自动化功能基于 Playwright，提供完整的浏览器控制能力。支持网页导航、表单填写、内容提取、截图生成等自动化任务。

## 特性

- ✅ 多浏览器支持（Chromium、Firefox、WebKit）
- ✅ 会话管理和复用
- ✅ 状态持久化（cookies、localStorage）
- ✅ 页面导航和等待
- ✅ 元素交互（点击、填写、选择）
- ✅ 内容提取（文本、属性、HTML）
- ✅ 截图和 PDF 生成
- ✅ JavaScript 执行
- ✅ URL 白名单安全控制
- ✅ 操作审计日志
- ✅ 资源限制和自动清理

## 安装

### 1. 安装依赖

```bash
# 使用 Poetry
poetry add playwright

# 或使用 pip
pip install playwright
```

### 2. 下载浏览器

```bash
# 运行安装脚本
python scripts/install_browsers.py

# 或手动安装
python -m playwright install
```

### 3. 验证安装

```bash
# 运行基础示例
python examples/browser_basic.py
```

## 快速开始

### 基本使用

```python
import asyncio
from bundled_skills.browser import browser_skill

async def main():
    # 导航到网页
    result = await browser_skill.navigate("https://example.com")
    print(f"页面标题: {result['data']['title']}")
    
    # 获取文本
    result = await browser_skill.get_text("h1")
    print(f"标题: {result['data']['text']}")
    
    # 截图
    await browser_skill.screenshot("screenshot.png", full_page=True)
    
    # 关闭
    await browser_skill.shutdown()

asyncio.run(main())
```

## 核心概念

### 会话管理

浏览器会话是一个独立的浏览器实例，包含：
- 浏览器进程
- 浏览器上下文（cookies、localStorage）
- 页面对象

```python
# 使用默认会话
await browser_skill.navigate("https://site1.com")

# 使用命名会话
await browser_skill.navigate("https://site2.com", session_id="session2")

# 关闭会话
await browser_skill.close_session("session2", save_state=True)
```

### 状态持久化

会话状态会自动保存到 `data/browser_sessions/{session_id}.json`：

```json
{
  "session_id": "default",
  "created_at": "2026-02-28T10:00:00Z",
  "cookies": [...],
  "localStorage": {...},
  "url": "https://example.com"
}
```

下次使用相同 session_id 时会自动恢复状态。

### 安全控制

启用 URL 白名单限制访问范围：

```python
browser_skill = BrowserSkill(
    enable_whitelist=True,
    url_whitelist=[
        "*.example.com",      # 通配符
        "https://trusted.com", # 完整 URL
        "github.com"          # 域名
    ]
)
```

## API 参考

### navigate(url, session_id, wait_until)

导航到 URL。

**参数**:
- `url` (str): 目标 URL
- `session_id` (str): 会话 ID，默认 "default"
- `wait_until` (str): 等待条件，可选 "load"、"domcontentloaded"、"networkidle"

**返回**:
```python
{
    "status": "success",
    "operation": "navigate",
    "data": {
        "url": "https://example.com",
        "title": "Example Domain",
        "status_code": 200
    }
}
```

### click(selector, session_id, timeout)

点击元素。

**参数**:
- `selector` (str): CSS 或 XPath 选择器
- `session_id` (str): 会话 ID
- `timeout` (int): 超时时间（毫秒）

### fill(selector, text, session_id, timeout)

填写输入框。

**参数**:
- `selector` (str): 元素选择器
- `text` (str): 输入文本
- `session_id` (str): 会话 ID
- `timeout` (int): 超时时间（毫秒）

### get_text(selector, session_id, timeout)

获取元素文本。

**返回**:
```python
{
    "status": "success",
    "operation": "get_text",
    "data": {
        "selector": "h1",
        "text": "Welcome",
        "url": "https://example.com"
    }
}
```

### screenshot(path, session_id, full_page, selector)

生成截图。

**参数**:
- `path` (str): 保存路径
- `session_id` (str): 会话 ID
- `full_page` (bool): 是否全页面截图
- `selector` (str): 元素选择器（截取特定元素）

### pdf(path, session_id, format)

生成 PDF。

**参数**:
- `path` (str): 保存路径
- `session_id` (str): 会话 ID
- `format` (str): 页面格式（A4、Letter、Legal）

### evaluate(script, session_id)

执行 JavaScript。

**参数**:
- `script` (str): JavaScript 代码
- `session_id` (str): 会话 ID

**示例**:
```python
result = await browser_skill.evaluate("""
    () => {
        return {
            title: document.title,
            links: document.querySelectorAll('a').length
        };
    }
""")
```

### wait_for_selector(selector, session_id, state, timeout)

等待元素出现或消失。

**参数**:
- `selector` (str): 元素选择器
- `session_id` (str): 会话 ID
- `state` (str): 等待状态（visible、hidden、attached、detached）
- `timeout` (int): 超时时间（毫秒）

## 配置

在 `config/browser.yaml` 中配置：

```yaml
browser:
  type: chromium
  headless: true
  max_sessions: 3
  idle_timeout: 300
  default_timeout: 30000
  
  security:
    enable_whitelist: false
    url_whitelist:
      - "*.example.com"
  
  storage:
    state_dir: "data/browser_sessions"
    screenshot_dir: "data/screenshots"
```

## 使用场景

### 1. 自动登录

```python
await browser_skill.navigate("https://example.com/login")
await browser_skill.fill("input[name='username']", "alice")
await browser_skill.fill("input[name='password']", "secret")
await browser_skill.click("button[type='submit']")
await browser_skill.wait_for_selector("#dashboard", state="visible")
```

### 2. 数据抓取

```python
await browser_skill.navigate("https://example.com/products")

products = await browser_skill.evaluate("""
    () => {
        return Array.from(document.querySelectorAll('.product'))
            .map(el => ({
                title: el.querySelector('.title').textContent,
                price: el.querySelector('.price').textContent
            }));
    }
""")
```

### 3. 网页监控

```python
async def monitor():
    while True:
        await browser_skill.navigate("https://example.com/status")
        status = await browser_skill.get_text("#status")
        
        if "error" in status["data"]["text"].lower():
            await browser_skill.screenshot("alert.png")
            # 发送告警...
        
        await asyncio.sleep(300)
```

### 4. 表单自动填写

```python
# 填写多个字段
fields = {
    "input[name='name']": "Alice",
    "input[name='email']": "alice@example.com",
    "textarea[name='message']": "Hello!"
}

for selector, value in fields.items():
    await browser_skill.fill(selector, value)

await browser_skill.click("button[type='submit']")
```

## 错误处理

所有操作在失败时返回错误信息：

```python
result = await browser_skill.click("#nonexistent")

if result["status"] == "error":
    print(f"操作失败: {result['error']}")
```

常见错误：
- `ElementNotFoundError`: 元素未找到
- `NavigationError`: 导航失败
- `TimeoutError`: 操作超时
- `SecurityError`: URL 不在白名单中
- `ResourceLimitError`: 超过资源限制

## 性能优化

### 1. 会话复用

```python
# 好 - 复用会话
for url in urls:
    await browser_skill.navigate(url, session_id="scraper")

# 差 - 每次创建新会话
for i, url in enumerate(urls):
    await browser_skill.navigate(url, session_id=f"session_{i}")
```

### 2. 合理超时

```python
# 快速操作使用短超时
await browser_skill.click("#button", timeout=5000)

# 慢速操作使用长超时
await browser_skill.navigate("https://slow-site.com", timeout=60000)
```

### 3. 无头模式

```python
# 生产环境使用无头模式
browser_skill = BrowserSkill(headless=True)

# 开发环境可以使用有头模式便于调试
browser_skill = BrowserSkill(headless=False)
```

### 4. 资源限制

```python
# 限制最大会话数
browser_skill = BrowserSkill(max_sessions=3)

# 设置空闲超时
browser_skill = BrowserSkill(idle_timeout=300)
```

## 故障排除

### 问题 1: 浏览器未安装

**错误**: `Executable doesn't exist`

**解决**:
```bash
python scripts/install_browsers.py
```

### 问题 2: 元素未找到

**错误**: `ElementNotFoundError`

**解决**:
- 检查选择器是否正确
- 使用 `wait_for_selector` 等待元素出现
- 增加超时时间

### 问题 3: 操作超时

**错误**: `TimeoutError`

**解决**:
- 增加 timeout 参数
- 检查网络连接
- 使用更宽松的 wait_until 条件

### 问题 4: 内存占用过高

**解决**:
- 减少 max_sessions
- 及时关闭不用的会话
- 使用无头模式

## 最佳实践

1. **使用会话复用**: 避免频繁创建浏览器实例
2. **及时关闭会话**: 不再使用的会话应该手动关闭
3. **合理设置超时**: 根据操作类型设置合适的超时时间
4. **启用安全控制**: 生产环境启用 URL 白名单
5. **监控资源使用**: 定期检查会话统计信息
6. **错误处理**: 始终检查操作结果的 status 字段
7. **日志记录**: 启用审计日志追踪操作历史

## 限制

- 最大并发会话数: 3 个（可配置）
- 默认操作超时: 30 秒
- 空闲会话自动关闭: 5 分钟
- 支持的浏览器: Chromium, Firefox, WebKit
- 不支持: Flash、Java Applet 等过时技术

## 更多资源

- [Playwright 官方文档](https://playwright.dev/python/)
- [CSS 选择器参考](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)
- [XPath 教程](https://www.w3schools.com/xml/xpath_intro.asp)
- [技能文档](../bundled_skills/browser/SKILL.md)

---

**版本**: 1.0.0  
**更新日期**: 2026-02-28
