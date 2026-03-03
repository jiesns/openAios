# 浏览器控制技能

基于 Playwright 的浏览器自动化功能，支持网页导航、元素交互、内容提取、截图生成等操作。

## 功能特性

- ✅ 多浏览器支持（Chromium、Firefox、WebKit）
- ✅ 会话管理和复用
- ✅ 页面导航和等待
- ✅ 元素交互（点击、填写、选择）
- ✅ 内容提取（文本、属性）
- ✅ 截图和 PDF 生成
- ✅ JavaScript 执行
- ✅ URL 白名单安全控制
- ✅ 操作审计日志

## 安装

```bash
# 安装 Playwright
pip install playwright

# 下载浏览器
python scripts/install_browsers.py
```

## 基本使用

### 1. 导航到网页

```python
result = await navigate(
    url="https://example.com",
    session_id="default",
    wait_until="load"  # load/domcontentloaded/networkidle
)

# 返回结果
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

### 2. 点击元素

```python
result = await click(
    selector="#submit-button",  # CSS 选择器
    session_id="default",
    timeout=30000  # 毫秒
)
```

### 3. 填写表单

```python
# 填写输入框
await fill(
    selector="input[name='username']",
    text="alice",
    session_id="default"
)

# 填写密码
await fill(
    selector="input[name='password']",
    text="secret123",
    session_id="default"
)

# 提交表单
await click(selector="button[type='submit']")
```

### 4. 获取文本内容

```python
result = await get_text(
    selector="h1.title",
    session_id="default"
)

# 返回结果
{
    "status": "success",
    "operation": "get_text",
    "data": {
        "selector": "h1.title",
        "text": "Welcome to Example",
        "url": "https://example.com"
    }
}
```

### 5. 截图

```python
# 全页面截图
await screenshot(
    path="screenshots/page.png",
    full_page=True,
    session_id="default"
)

# 元素截图
await screenshot(
    path="screenshots/element.png",
    selector="#main-content",
    session_id="default"
)
```

### 6. 生成 PDF

```python
await pdf(
    path="output/page.pdf",
    format="A4",  # A4/Letter/Legal
    session_id="default"
)
```

### 7. 执行 JavaScript

```python
result = await evaluate(
    script="document.title",
    session_id="default"
)

# 复杂脚本
result = await evaluate(
    script="""
        () => {
            return {
                title: document.title,
                links: Array.from(document.querySelectorAll('a')).length
            };
        }
    """,
    session_id="default"
)
```

### 8. 等待元素

```python
# 等待元素可见
await wait_for_selector(
    selector="#loading-indicator",
    state="visible",
    timeout=10000
)

# 等待元素消失
await wait_for_selector(
    selector="#loading-indicator",
    state="hidden",
    timeout=10000
)
```

## 高级用法

### 会话管理

```python
# 使用命名会话
await navigate(url="https://site1.com", session_id="session1")
await navigate(url="https://site2.com", session_id="session2")

# 关闭会话
await browser_skill.close_session(
    session_id="session1",
    save_state=True  # 保存 cookies 和 localStorage
)
```

### 状态持久化

会话状态会自动保存到 `data/browser_sessions/{session_id}.json`，包括：
- Cookies
- localStorage
- 当前 URL

下次使用相同 session_id 时会自动恢复状态。

### 安全控制

```python
# 启用 URL 白名单
browser_skill = BrowserSkill(
    enable_whitelist=True,
    url_whitelist=[
        "*.example.com",
        "https://trusted.com",
        "github.com"
    ]
)

# 尝试访问不在白名单的 URL 会抛出 SecurityError
```

### 获取统计信息

```python
stats = await browser_skill.get_stats()

# 返回结果
{
    "total_sessions": 2,
    "max_sessions": 3,
    "browser_type": "chromium",
    "headless": True,
    "idle_timeout": 300,
    "sessions": [
        {
            "id": "default",
            "created_at": "2026-02-28T10:00:00",
            "last_used": "2026-02-28T10:05:00",
            "idle_seconds": 120
        }
    ]
}
```

## 选择器语法

支持 CSS 选择器和 XPath：

```python
# CSS 选择器
"#id"                    # ID
".class"                 # 类名
"tag"                    # 标签
"[name='value']"         # 属性
"parent > child"         # 子元素
"element:nth-child(2)"   # 第 N 个子元素

# XPath
"//div[@id='content']"
"//button[text()='Submit']"
```

## 错误处理

所有操作在失败时返回错误信息：

```python
result = await click(selector="#nonexistent")

# 返回结果
{
    "status": "error",
    "operation": "click",
    "error": "点击失败: #nonexistent - Element not found"
}
```

常见错误类型：
- `ElementNotFoundError`: 元素未找到
- `NavigationError`: 导航失败
- `TimeoutError`: 操作超时
- `SecurityError`: URL 不在白名单中

## 实用示例

### 示例 1: 自动登录

```python
# 导航到登录页
await navigate("https://example.com/login")

# 填写表单
await fill("input[name='username']", "alice")
await fill("input[name='password']", "secret123")

# 提交
await click("button[type='submit']")

# 等待跳转
await wait_for_selector("#dashboard", state="visible")

# 验证登录成功
result = await get_text("h1.welcome")
print(result["data"]["text"])  # "Welcome, Alice!"
```

### 示例 2: 数据抓取

```python
# 导航到目标页面
await navigate("https://example.com/products")

# 获取所有产品标题
titles = await evaluate("""
    () => {
        return Array.from(document.querySelectorAll('.product-title'))
            .map(el => el.textContent.trim());
    }
""")

print(titles["data"]["result"])
```

### 示例 3: 网页监控

```python
import asyncio

async def monitor_page():
    while True:
        # 刷新页面
        await navigate("https://example.com/status")
        
        # 检查状态
        status = await get_text("#status-indicator")
        
        if "error" in status["data"]["text"].lower():
            # 截图保存证据
            await screenshot(
                path=f"alerts/error_{datetime.now().isoformat()}.png",
                full_page=True
            )
            # 发送告警...
        
        # 等待 5 分钟
        await asyncio.sleep(300)
```

## 配置

在 `config/browser.yaml` 中配置：

```yaml
browser:
  type: chromium  # chromium/firefox/webkit
  headless: true
  max_sessions: 3
  idle_timeout: 300  # 秒
  default_timeout: 30000  # 毫秒
  
  security:
    enable_whitelist: false
    url_whitelist:
      - "*.example.com"
      - "https://trusted.com"
  
  state_dir: "data/browser_sessions"
  screenshot_dir: "data/screenshots"
```

## 性能建议

1. **复用会话**: 使用相同的 session_id 避免重复创建浏览器
2. **及时关闭**: 不再使用的会话应该手动关闭
3. **合理超时**: 根据网络情况调整超时时间
4. **无头模式**: 生产环境使用 headless=True 节省资源
5. **限制并发**: 通过 max_sessions 控制资源使用

## 限制

- 最大并发会话数: 3 个（可配置）
- 默认操作超时: 30 秒
- 空闲会话自动关闭: 5 分钟
- 支持的浏览器: Chromium, Firefox, WebKit

## 故障排除

### 问题 1: 浏览器未安装

```bash
# 运行安装脚本
python scripts/install_browsers.py
```

### 问题 2: 元素未找到

- 检查选择器是否正确
- 增加等待时间
- 使用 `wait_for_selector` 等待元素出现

### 问题 3: 操作超时

- 增加 timeout 参数
- 检查网络连接
- 使用更宽松的 wait_until 条件

## 更多信息

- [Playwright 文档](https://playwright.dev/python/)
- [CSS 选择器参考](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Selectors)
- [XPath 教程](https://www.w3schools.com/xml/xpath_intro.asp)

---

**版本**: 1.0.0  
**更新日期**: 2026-02-28
