# AIOS Core Module

核心模块提供 AIOS v2 的基础功能，包括会话管理和会话压缩。

## 模块

### Session Compaction（会话压缩）

自动监控会话 token 使用量，在接近上下文限制时触发压缩和记忆刷新。

## 快速开始

### 会话压缩

```python
from aios.core.session_compaction import SessionCompaction

# 创建压缩管理器
compaction = SessionCompaction(
    threshold=100000,  # token 阈值
    reserve=20000,     # 保留的 token 数量
    model="gpt-4"      # 模型名称
)

# 检查并压缩会话
messages = [
    {'role': 'system', 'content': 'You are a helpful assistant.'},
    {'role': 'user', 'content': 'Hello!'},
    # ... 更多消息
]

result = await compaction.check_and_compact(messages)

if result['compacted']:
    print(f"压缩完成，节省了 {result['compaction_result']['tokens_saved']} tokens")
    compacted_messages = result['compaction_result']['compacted_messages']
```

### Token 计数

```python
from aios.core.session_compaction import TokenCounter

# 创建计数器
counter = TokenCounter(model="gpt-4")

# 计算文本 token
tokens = counter.count("Hello, world!")
print(f"Token 数量: {tokens}")

# 添加消息并计数
message = {'role': 'user', 'content': 'Hello!'}
tokens = counter.add_message(message)
print(f"消息 token: {tokens}")
print(f"总 token: {counter.get_total()}")
```

## API 参考

### SessionCompaction

#### `__init__(threshold, reserve, model, memory_callback, compaction_callback)`

创建会话压缩管理器。

**参数**:
- `threshold` (int): token 阈值，超过此值触发压缩，默认 100000
- `reserve` (int): 保留的 token 数量，默认 20000
- `model` (str): 模型名称，用于 token 计数，默认 "gpt-4"
- `memory_callback` (Callable, optional): 记忆刷新回调函数
- `compaction_callback` (Callable, optional): 压缩回调函数

#### `count_tokens(text: str) -> int`

计算文本的 token 数量。

**参数**:
- `text` (str): 文本内容

**返回**: token 数量

#### `count_messages_tokens(messages: List[Dict]) -> int`

计算消息列表的 token 数量。

**参数**:
- `messages` (List[Dict]): 消息列表

**返回**: 总 token 数量

#### `should_compact(current_tokens: int) -> bool`

检查是否应该触发压缩。

**参数**:
- `current_tokens` (int): 当前 token 数量

**返回**: 是否应该压缩

#### `async flush_memory(messages: List[Dict]) -> dict`

刷新记忆：将重要信息保存到长期记忆。

**参数**:
- `messages` (List[Dict]): 消息列表

**返回**: 刷新结果字典

#### `async compact_session(messages: List[Dict], current_tokens: int) -> dict`

压缩会话：保留重要消息，删除或总结其他消息。

**参数**:
- `messages` (List[Dict]): 消息列表
- `current_tokens` (int): 当前 token 数量

**返回**: 压缩结果字典

#### `async check_and_compact(messages: List[Dict]) -> dict`

检查并在需要时压缩会话。

**参数**:
- `messages` (List[Dict]): 消息列表

**返回**: 操作结果字典

#### `get_stats() -> dict`

获取统计信息。

**返回**: 统计信息字典

#### `reset_stats()`

重置统计信息。

### TokenCounter

#### `__init__(model: str = "gpt-4")`

创建 token 计数器。

**参数**:
- `model` (str): 模型名称

#### `count(text: str) -> int`

计算文本的 token 数量。

#### `add_message(message: Dict) -> int`

添加消息并计算 token。

**返回**: 消息的 token 数量

#### `get_total() -> int`

获取总 token 数量。

#### `get_message_tokens() -> List[int]`

获取每条消息的 token 数量。

#### `reset()`

重置计数器。

## 使用场景

### 1. 自动会话压缩

```python
# 在每次对话前检查
async def handle_message(messages, new_message):
    messages.append(new_message)
    
    # 检查并压缩
    result = await compaction.check_and_compact(messages)
    
    if result['compacted']:
        # 使用压缩后的消息
        messages = result['compaction_result']['compacted_messages']
    
    return messages
```

### 2. 自定义压缩策略

```python
async def custom_compaction(messages, tokens_to_remove):
    # 自定义压缩逻辑
    # 例如：只保留最近 10 条消息
    return messages[-10:]

compaction = SessionCompaction(
    threshold=100000,
    compaction_callback=custom_compaction
)
```

### 3. 记忆刷新集成

```python
from aios.memory.markdown_memory import MarkdownMemory

memory = MarkdownMemory(workspace)

async def memory_callback(messages):
    # 提取重要信息
    important_items = []
    for msg in messages:
        if is_important(msg):
            await memory.append_daily(msg['content'], "对话记录")
            important_items.append(msg)
    
    return important_items

compaction = SessionCompaction(
    threshold=100000,
    memory_callback=memory_callback
)
```

### 4. Token 监控

```python
counter = TokenCounter()

# 跟踪会话 token
for message in messages:
    tokens = counter.add_message(message)
    print(f"消息 token: {tokens}, 总计: {counter.get_total()}")

# 检查是否接近限制
if counter.get_total() > 90000:
    print("警告：接近 token 限制")
```

## 压缩策略

### 默认策略

默认压缩策略：
1. 保留所有系统消息
2. 从旧消息开始删除，直到达到目标 token 数
3. 添加一个总结消息说明删除了多少条消息

### 自定义策略

可以通过 `compaction_callback` 参数提供自定义压缩策略：

```python
async def smart_compaction(messages, tokens_to_remove):
    """智能压缩策略"""
    # 1. 保留系统消息
    system_msgs = [m for m in messages if m['role'] == 'system']
    other_msgs = [m for m in messages if m['role'] != 'system']
    
    # 2. 计算每条消息的重要性
    importance = calculate_importance(other_msgs)
    
    # 3. 按重要性排序
    sorted_msgs = sorted(
        zip(other_msgs, importance),
        key=lambda x: x[1],
        reverse=True
    )
    
    # 4. 保留重要消息
    kept_msgs = []
    removed_tokens = 0
    
    for msg, imp in sorted_msgs:
        msg_tokens = compaction.count_tokens(msg['content'])
        if removed_tokens < tokens_to_remove and imp < threshold:
            removed_tokens += msg_tokens
        else:
            kept_msgs.append(msg)
    
    return system_msgs + kept_msgs
```

## 性能考虑

### Token 计数
- 使用 tiktoken 库进行精确计数
- 计数速度: ~100ms/1000 条消息
- 内存占用: 最小

### 压缩性能
- 压缩延迟: <5s
- 节省率: 30-70%
- 不阻塞主线程

### 最佳实践
1. 设置合理的阈值（建议 80-90% 的上下文限制）
2. 保留足够的 reserve（建议 15-20% 的上下文限制）
3. 定期刷新记忆到长期存储
4. 监控压缩统计信息

## 故障排除

### Token 计数不准确

确保使用正确的模型名称：

```python
# 对于 GPT-4
compaction = SessionCompaction(model="gpt-4")

# 对于 GPT-3.5
compaction = SessionCompaction(model="gpt-3.5-turbo")
```

### 压缩后会话仍然过大

调整阈值和保留值：

```python
compaction = SessionCompaction(
    threshold=80000,  # 降低阈值
    reserve=30000     # 增加保留
)
```

### 重要消息被删除

使用自定义压缩策略保护重要消息。

## 与其他系统集成

### 与 Markdown 记忆层集成

```python
from aios.memory.markdown_memory import MarkdownMemory
from aios.core.session_compaction import SessionCompaction

memory = MarkdownMemory(workspace)

async def memory_callback(messages):
    # 保存到长期记忆
    for msg in messages:
        await memory.append_daily(
            f"{msg['role']}: {msg['content']}",
            "对话记录"
        )
    return []

compaction = SessionCompaction(memory_callback=memory_callback)
```

### 与 Agent 集成

```python
class Agent:
    def __init__(self):
        self.compaction = SessionCompaction(threshold=100000)
        self.messages = []
    
    async def chat(self, user_message):
        # 添加用户消息
        self.messages.append({
            'role': 'user',
            'content': user_message
        })
        
        # 检查并压缩
        result = await self.compaction.check_and_compact(self.messages)
        if result['compacted']:
            self.messages = result['compaction_result']['compacted_messages']
        
        # 调用 LLM
        response = await self.llm.chat(self.messages)
        
        # 添加助手消息
        self.messages.append({
            'role': 'assistant',
            'content': response
        })
        
        return response
```

## 示例

完整示例请参考 `examples/session_compaction_example.py`（待创建）。

## 许可证

MIT License
