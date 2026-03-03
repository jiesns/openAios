# Markdown 记忆层

透明、可编辑的记忆系统，基于 Markdown 文件存储。

## 特性

- **透明可见**: 所有记忆存储在 Markdown 文件中，用户可以直接查看
- **可编辑**: 用户可以直接编辑 Markdown 文件，系统会读取修改
- **分层存储**: 长期记忆 + 每日日志
- **智能加载**: "今天+昨天"策略，平衡性能和上下文
- **全文搜索**: 快速搜索所有记忆内容

## 文件结构

```
workspace/
├── MEMORY.md              # 长期记忆
└── memory/                # 每日日志目录
    ├── 2026-03-01.md     # 今天的日志
    ├── 2026-02-28.md     # 昨天的日志
    └── ...
```

## 快速开始

```python
from pathlib import Path
from aios.memory.markdown_memory import MarkdownMemory

# 创建记忆管理器
workspace = Path("./workspace")
memory = MarkdownMemory(workspace)

# 追加到今天的日志
await memory.append_daily("用户询问了关于 Python 的问题", "对话记录")

# 更新长期记忆
await memory.update_long_term("用户偏好使用 Python 3.11+", "偏好设置")

# 加载最近的记忆（今天+昨天）
recent = await memory.load_recent(days=2)

# 搜索记忆
results = await memory.search("Python")
```

## API 参考

### MarkdownMemory

#### `__init__(workspace_path: Path)`

创建记忆管理器。

**参数**:
- `workspace_path`: 工作空间路径

#### `async load_recent(days: int = 2) -> str`

加载最近的记忆（长期记忆 + 最近几天的日志）。

**参数**:
- `days`: 加载最近几天的日志，默认 2 天

**返回**: 组合的记忆内容

#### `async append_daily(content: str, section: str = "对话记录")`

追加内容到今天的日志。

**参数**:
- `content`: 要追加的内容
- `section`: 要追加到的章节，默认"对话记录"

#### `async update_long_term(content: str, section: str = "重要信息")`

更新长期记忆。

**参数**:
- `content`: 要更新的内容
- `section`: 要更新的章节，默认"重要信息"

#### `async search(query: str) -> List[str]`

搜索记忆内容。

**参数**:
- `query`: 搜索关键词

**返回**: 匹配的内容片段列表

#### `async get_stats() -> dict`

获取记忆统计信息。

**返回**: 包含以下键的字典：
- `long_term_size`: 长期记忆文件大小（字节）
- `daily_logs_count`: 每日日志文件数量
- `total_size`: 总大小（字节）

## MEMORY.md 结构

```markdown
# 长期记忆

## 重要信息
[重要的长期信息]

## 偏好设置
[用户偏好和设置]

## 学到的知识
[积累的知识]

## 待办事项
[待办事项列表]

---
*最后更新: 2026-03-01 10:30:00*
```

## 每日日志结构

```markdown
# 2026年03月01日 日志

## 对话记录
[今天的对话内容]

## 重要事件
[今天的重要事件]

## 学习内容
[今天学到的内容]

---
*创建时间: 2026-03-01 08:00:00*
```

## 使用场景

### 1. 对话跟踪

```python
# 记录对话
await memory.append_daily("用户: 如何使用 asyncio?", "对话记录")
await memory.append_daily("助手: asyncio 是...", "对话记录")
```

### 2. 知识积累

```python
# 积累知识
knowledge = "Python asyncio 是用于编写并发代码的库"
await memory.update_long_term(knowledge, "学到的知识")
```

### 3. 用户偏好

```python
# 保存用户偏好
preferences = "用户偏好使用 Python 3.11+\n喜欢详细的代码注释"
await memory.update_long_term(preferences, "偏好设置")
```

### 4. 记忆搜索

```python
# 搜索相关记忆
results = await memory.search("Python")
for result in results:
    print(result)
```

## 最佳实践

1. **定期更新长期记忆**: 将重要信息从每日日志提升到长期记忆
2. **使用合适的章节**: 根据内容类型选择合适的章节
3. **保持简洁**: 避免在记忆中存储过多细节
4. **手动编辑**: 可以直接编辑 Markdown 文件来整理记忆
5. **定期清理**: 删除过时的每日日志文件

## 与其他系统集成

### 与 ChromaDB 集成

```python
# Markdown 用于透明存储，ChromaDB 用于向量搜索
await markdown_memory.append_daily(content, "对话记录")
await chroma_memory.add_memory(content, metadata)
```

### 与 Agent 集成

```python
# 在 Agent 初始化时加载记忆
recent_memory = await memory.load_recent(days=2)
agent.set_context(recent_memory)
```

## 性能考虑

- **文件大小**: 建议单个文件不超过 1MB
- **日志保留**: 建议保留最近 30 天的日志
- **搜索范围**: 默认搜索最近 7 天的日志
- **加载策略**: 默认"今天+昨天"，可根据需要调整

## 故障排除

### 文件权限错误

确保工作空间目录有写权限：

```bash
chmod -R 755 workspace/
```

### 编码问题

所有文件使用 UTF-8 编码，确保编辑器设置正确。

### 文件损坏

如果文件损坏，可以手动修复或删除重建：

```bash
rm workspace/MEMORY.md
# 系统会自动重建
```

## 示例

完整示例请参考 `examples/markdown_memory_example.py`。

## 许可证

MIT License
