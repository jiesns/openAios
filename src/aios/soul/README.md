# AIOS v2 - SOUL 动态个性系统

通过 Markdown 文件定义代理的个性，系统在运行时动态加载并注入到系统提示中，使每个代理拥有独特且持久的个性特征。

## 功能特性

- ✅ Markdown 格式定义代理个性
- ✅ 动态加载到系统提示
- ✅ 多代理独立配置
- ✅ 热重载支持
- ✅ 内容验证和安全检查
- ✅ 高效的缓存机制
- ✅ 文件监控自动重载

## 快速开始

### 1. 创建 SOUL 文件

在代理的工作空间创建 `SOUL.md` 文件：

```markdown
# SOUL: 技术助手

## 身份 (Identity)

- **名称**: TechHelper
- **角色**: 技术助手
- **主题**: 软件开发和技术支持
- **Emoji**: 🔧

## 沟通风格 (Communication Style)

- **正式程度**: technical
- **语气**: professional
- **语言偏好**: 精确、技术性、包含代码示例

## 行为准则 (Behavior Guidelines)

1. 提供准确的技术信息和代码示例
2. 解释技术概念时由浅入深
3. 主动提供最佳实践建议
4. 承认不确定性，不编造信息

## 领域专长 (Domain Expertise)

- Python 编程
- Web 开发
- 系统架构
- 调试和问题解决
```

### 2. 使用 SOUL 系统

```python
from aios.soul import SoulSystem, SoulConfig
from pathlib import Path

# 创建配置
config = SoulConfig(
    enabled=True,
    hot_reload=True,
    max_length=4000
)

# 创建 SOUL 系统
soul_system = SoulSystem(config)

# 加载 SOUL
agent_id = "my_agent"
workspace_path = Path("./workspace/my_agent")
soul = await soul_system.load_soul(agent_id, workspace_path)

# 注入到系统提示
base_prompt = "你是一个有帮助的助手。"
system_prompt = soul_system.inject_to_prompt(soul, base_prompt)

print(system_prompt)
```

## SOUL 文件格式

### 必需部分

#### 1. 身份 (Identity)

定义代理的基本身份信息。

```markdown
## 身份 (Identity)

- **名称**: [代理名称]
- **角色**: [代理角色]
- **主题**: [可选，专长领域]
- **Emoji**: [可选，代表 emoji]
```

#### 2. 沟通风格 (Communication Style)

定义代理的沟通方式。

```markdown
## 沟通风格 (Communication Style)

- **正式程度**: formal/casual/technical
- **语气**: friendly/professional/enthusiastic
- **语言偏好**: [可选，如：简洁、详细、技术性]
```

#### 3. 行为准则 (Behavior Guidelines)

定义代理的行为规范。

```markdown
## 行为准则 (Behavior Guidelines)

1. [准则 1]
2. [准则 2]
3. [准则 3]
```

### 可选部分

#### 4. 伦理边界 (Ethical Boundaries)

定义代理的伦理限制。

```markdown
## 伦理边界 (Ethical Boundaries)

- [边界 1]
- [边界 2]
```

#### 5. 领域专长 (Domain Expertise)

列出代理的专业领域。

```markdown
## 领域专长 (Domain Expertise)

- [专长 1]
- [专长 2]
```

#### 6. 示例对话 (Example Dialogues)

提供示例对话展示期望的交互方式。

```markdown
## 示例对话 (Example Dialogues)

### 示例 1

**用户**: [用户消息]

**代理**: [代理响应]
```

## 核心组件

### SoulSystem

主系统，协调所有组件。

```python
from aios.soul import SoulSystem, SoulConfig

config = SoulConfig(enabled=True, hot_reload=True)
system = SoulSystem(config)

# 加载 SOUL
soul = await system.load_soul("agent_id", workspace_path)

# 重新加载
soul = await system.reload_soul("agent_id", workspace_path)

# 注入到提示
prompt = system.inject_to_prompt(soul, base_prompt)

# 获取统计信息
stats = await system.get_stats()

# 关闭系统
await system.shutdown()
```

### SoulLoader

加载和解析 SOUL 文件。

```python
from aios.soul import SoulLoader
from pathlib import Path

loader = SoulLoader(Path("./workspace/agent"))
soul = await loader.load()
```

### SoulValidator

验证 SOUL 内容。

```python
from aios.soul import SoulValidator

validator = SoulValidator(max_length=4000)
result = validator.validate(soul)

if result.is_valid:
    print("验证通过")
else:
    print(f"验证失败: {result.errors}")

if result.warnings:
    print(f"警告: {result.warnings}")
```

### SoulCache

缓存已加载的 SOUL。

```python
from aios.soul import SoulCache

cache = SoulCache(max_size=100)

# 获取缓存
soul = await cache.get("agent_id")

# 设置缓存
await cache.set("agent_id", soul, file_mtime)

# 使缓存失效
await cache.invalidate("agent_id")

# 获取统计信息
stats = await cache.get_stats()
```

### FileWatcher

监控文件变化。

```python
from aios.soul import FileWatcher
from pathlib import Path

async def on_change(agent_id: str, file_path: Path):
    print(f"文件变化: {agent_id}")

watcher = FileWatcher(callback=on_change)

# 监控文件
await watcher.watch("agent_id", Path("./workspace/agent/SOUL.md"))

# 停止监控
await watcher.unwatch("agent_id")
```

## 配置选项

```python
from aios.soul import SoulConfig

config = SoulConfig(
    enabled=True,              # 是否启用 SOUL 系统
    default_path="SOUL.md",    # SOUL 文件名
    hot_reload=True,           # 是否启用热重载
    max_length=4000,           # 最大长度限制
    templates_dir="./templates/souls"  # 模板目录
)

# 验证配置
config.validate()
```

## 安全特性

### 提示注入检测

系统会自动检测可疑的提示注入模式：

- 忽略之前的指令
- 系统角色切换
- 忘记指令
- 新指令
- 特殊标记

如果检测到可疑模式，验证器会发出警告。

### 内容限制

- 长度限制：默认 4000 字符
- 格式限制：只允许标准 Markdown
- 字符过滤：过滤控制字符

### 权限控制

代理只能访问自己工作空间内的 SOUL 文件，防止路径遍历攻击。

## 性能优化

### 缓存策略

- LRU 缓存限制内存使用
- 缓存键：agent_id + file_mtime
- 文件修改时自动失效

### 异步加载

- 使用 asyncio 异步读取
- 避免阻塞主循环

### 文件监控

- 轮询方式检查文件变化
- 可配置检查间隔
- 自动重载变化的文件

## SOUL 模板

系统提供多个预定义模板：

### 技术助手

专注于技术支持和编程帮助。

### 创意伙伴

鼓励创意思维和头脑风暴。

### 研究助手

专注于研究和分析任务。

## 最佳实践

1. **保持简洁**：SOUL 内容应该简洁明了，避免过长
2. **明确准则**：行为准则应该具体可执行
3. **提供示例**：示例对话有助于展示期望的交互方式
4. **定期更新**：根据使用反馈调整 SOUL 内容
5. **测试验证**：修改后测试验证效果

## 故障排除

### SOUL 文件未加载

- 检查文件是否存在于正确的位置
- 检查文件权限
- 查看日志了解详细错误

### 验证失败

- 检查是否包含所有必需部分
- 检查内容长度是否超过限制
- 查看验证错误信息

### 热重载不工作

- 确认 `hot_reload` 配置为 `True`
- 检查文件监控是否正常启动
- 查看日志了解监控状态

## 示例

查看 `examples/soul_example.py` 获取完整示例。

## 许可证

MIT License
