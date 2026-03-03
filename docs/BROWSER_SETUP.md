# 浏览器自动化设置指南

## 安装步骤

### 1. 安装 Playwright

```bash
# 使用 pip 安装
pip install playwright

# 或使用 Poetry（如果使用 Poetry 管理依赖）
poetry add playwright
```

### 2. 下载浏览器

```bash
# 方式 1: 使用安装脚本
python scripts/install_browsers.py

# 方式 2: 手动安装
python -m playwright install

# 方式 3: 只安装 Chromium
python -m playwright install chromium
```

### 3. 验证安装

```bash
# 检查 Playwright 是否安装
python -c "import playwright; print('Playwright installed successfully')"

# 检查浏览器是否安装
python -m playwright install --help
```

### 4. 运行示例

```bash
# 基础示例
python examples/browser_basic.py

# 表单填写示例
python examples/browser_form_filling.py
```

## 故障排除

### 问题 1: ModuleNotFoundError: No module named 'playwright'

**解决方案**:
```bash
pip install playwright
```

### 问题 2: Executable doesn't exist

**解决方案**:
```bash
python -m playwright install
```

### 问题 3: 导入错误

确保从项目根目录运行示例：
```bash
cd aios-v2
python examples/browser_basic.py
```

### 问题 4: 权限错误（Linux/Mac）

```bash
# 给脚本添加执行权限
chmod +x scripts/install_browsers.py
```

## 系统要求

- Python 3.11+
- 至少 500MB 磁盘空间（用于浏览器）
- 至少 2GB RAM
- Windows/Linux/macOS

## 浏览器大小

- Chromium: ~300MB
- Firefox: ~200MB
- WebKit: ~150MB

## 可选配置

### 使用代理

```python
browser_skill = BrowserSkill(
    browser_type="chromium",
    headless=True,
    proxy={
        "server": "http://proxy.example.com:8080",
        "username": "user",
        "password": "pass"
    }
)
```

### 自定义用户代理

在 `config/browser.yaml` 中配置：

```yaml
browser:
  launch_options:
    user_agent: "Custom User Agent String"
```

## 下一步

- 阅读 [完整文档](browser-automation.md)
- 查看 [技能文档](../bundled_skills/browser/SKILL.md)
- 运行 [示例代码](../examples/)

---

**更新日期**: 2026-02-28
