# 浏览器自动化模块

基于 Playwright 的浏览器控制功能。

## 快速开始

### 1. 安装

```bash
# 安装 Playwright
pip install playwright

# 下载浏览器
python scripts/install_browsers.py
```

### 2. 基本使用

```python
import asyncio
from bundled_skills.browser import browser_skill

async def main():
    # 导航
    await browser_skill.navigate("https://example.com")
    
    # 获取文本
    result = await browser_skill.get_text("h1")
    print(result["data"]["text"])
    
    # 截图
    await browser_skill.screenshot("page.png", full_page=True)
    
    # 关闭
    await browser_skill.shutdown()

asyncio.run(main())
```

## 功能特性

- ✅ 多浏览器支持（Chromium、Firefox、WebKit）
- ✅ 会话管理和复用
- ✅ 状态持久化
- ✅ 页面导航和等待
- ✅ 元素交互
- ✅ 内容提取
- ✅ 截图和 PDF
- ✅ JavaScript 执行
- ✅ 安全控制

## 文档

- [完整文档](../../docs/browser-automation.md)
- [技能文档](../../bundled_skills/browser/SKILL.md)
- [实施总结](../../.kiro/specs/browser-automation-01/IMPLEMENTATION_SUMMARY.md)

## 示例

- [基础示例](../../examples/browser_basic.py)
- [表单填写](../../examples/browser_form_filling.py)

## 架构

```
browser/
├── __init__.py          # 模块初始化
├── session.py           # 会话管理
├── manager.py           # 会话管理器
├── security.py          # 安全控制
├── operations.py        # 浏览器操作
└── exceptions.py        # 异常类
```

## API 参考

### BrowserSkill

主要技能类，提供所有浏览器操作。

```python
from bundled_skills.browser import browser_skill

# 导航
await browser_skill.navigate(url, session_id="default")

# 点击
await browser_skill.click(selector, session_id="default")

# 填写
await browser_skill.fill(selector, text, session_id="default")

# 获取文本
await browser_skill.get_text(selector, session_id="default")

# 截图
await browser_skill.screenshot(path, full_page=False)

# PDF
await browser_skill.pdf(path, format="A4")

# JavaScript
await browser_skill.evaluate(script, session_id="default")

# 等待
await browser_skill.wait_for_selector(selector, state="visible")

# 统计
stats = await browser_skill.get_stats()

# 关闭
await browser_skill.close_session(session_id="default")
await browser_skill.shutdown()
```

### BrowserSessionManager

会话管理器，管理浏览器实例。

```python
from aios.browser import BrowserSessionManager

manager = BrowserSessionManager(
    browser_type="chromium",
    headless=True,
    max_sessions=3,
    idle_timeout=300
)

await manager.initialize()
session = await manager.get_session("session1")
await manager.close_session("session1")
await manager.shutdown()
```

### SecurityManager

安全管理器，控制 URL 访问。

```python
from aios.browser import SecurityManager

security = SecurityManager(
    url_whitelist=["*.example.com"],
    enable_whitelist=True
)

security.check_url("https://example.com")  # OK
security.check_url("https://evil.com")     # SecurityError
```

## 配置

在 `config/browser.yaml` 中配置：

```yaml
browser:
  type: chromium
  headless: true
  max_sessions: 3
  idle_timeout: 300
  
  security:
    enable_whitelist: false
    url_whitelist: []
```

## 错误处理

```python
result = await browser_skill.click("#button")

if result["status"] == "error":
    print(f"错误: {result['error']}")
else:
    print("成功!")
```

## 性能优化

1. **复用会话**: 使用相同 session_id
2. **及时关闭**: 不用的会话要关闭
3. **合理超时**: 根据操作设置超时
4. **无头模式**: 生产环境用 headless=True

## 故障排除

### 浏览器未安装

```bash
python scripts/install_browsers.py
```

### 元素未找到

```python
# 等待元素出现
await browser_skill.wait_for_selector("#element")
await browser_skill.click("#element")
```

### 操作超时

```python
# 增加超时时间
await browser_skill.click("#button", timeout=60000)
```

## 更多信息

- [Playwright 文档](https://playwright.dev/python/)
- [完整文档](../../docs/browser-automation.md)

---

**版本**: 1.0.0  
**更新日期**: 2026-02-28
