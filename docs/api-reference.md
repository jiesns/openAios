# AIOS v2 API 参考

## 目录

1. [核心 API](#核心-api)
2. [Gateway API](#gateway-api)
3. [代理 API](#代理-api)
4. [LLM API](#llm-api)
5. [记忆 API](#记忆-api)
6. [技能 API](#技能-api)
7. [工具 API](#工具-api)
8. [监控 API](#监控-api)

---

## 核心 API

### Config

配置管理类

```python
from aios.core import Config

# 从文件加载
config = Config.from_file("config.yaml")

# 从字典创建
config = Config.from_dict({
    "gateway": {"host": "0.0.0.0", "port": 8765}
})

# 访问配置
print(config.gateway.host)
print(config.gateway.port)
```

**方法**:

#### `Config.from_file(path: str) -> Config`

从 YAML 文件加载配置

**参数**:
- `path` (str): 配置文件路径

**返回**: Config 实例

**异常**:
- `FileNotFoundError`: 文件不存在
- `yaml.YAMLError`: YAML 格式错误

#### `Config.from_dict(data: dict) -> Config`

从字典创建配置

**参数**:
- `data` (dict): 配置字典

**返回**: Config 实例

#### `Config.validate() -> bool`

验证配置有效性

**返回**: 是否有效

---

### EventLoop

事件驱动循环

```python
from aios.core import EventLoop

loop = EventLoop()

# 注册事件处理器
@loop.on("message")
async def handle_message(data: dict):
    print(f"收到消息: {data}")

# 发出事件
await loop.emit("message", {"content": "Hello"})

# 启动循环
await loop.run()
```

**方法**:

#### `on(event: str, handler: Callable) -> None`

注册事件处理器

**参数**:
- `event` (str): 事件名称
- `handler` (Callable): 处理函数

#### `emit(event: str, data: dict) -> None`

发出事件

**参数**:
- `event` (str): 事件名称
- `data` (dict): 事件数据

#### `run() -> None`

启动事件循环

---

### SessionManager

会话管理器

```python
from aios.core import SessionManager

session_mgr = SessionManager(config)

# 创建会话
session_id = await session_mgr.create_session(
    user_id="user_001",
    agent_role="coder"
)

# 发送消息
response = await session_mgr.send_message(
    session_id=session_id,
    content="Hello"
)

# 获取会话
session = await session_mgr.get_session(session_id)

# 关闭会话
await session_mgr.close_session(session_id)
```

**方法**:

#### `create_session(user_id: str, agent_role: str, **kwargs) -> str`

创建新会话

**参数**:
- `user_id` (str): 用户 ID
- `agent_role` (str): 代理角色
- `**kwargs`: 其他参数

**返回**: 会话 ID

#### `send_message(session_id: str, content: str) -> dict`

发送消息到会话

**参数**:
- `session_id` (str): 会话 ID
- `content` (str): 消息内容

**返回**: 响应字典

#### `get_session(session_id: str) -> dict | None`

获取会话信息

**参数**:
- `session_id` (str): 会话 ID

**返回**: 会话信息或 None

#### `close_session(session_id: str) -> None`

关闭会话

**参数**:
- `session_id` (str): 会话 ID

---

## Gateway API

### Gateway

Gateway 控制平面

```python
from aios.gateway import Gateway

gateway = Gateway(config)

# 启动
await gateway.start()

# 路由消息
response = await gateway.route_message({
    "type": "user_message",
    "session_id": "session_001",
    "content": "Hello"
})

# 停止
await gateway.stop()
```

**方法**:

#### `start() -> None`

启动 Gateway

#### `stop() -> None`

停止 Gateway

#### `route_message(message: dict) -> dict`

路由消息

**参数**:
- `message` (dict): 消息字典

**返回**: 响应字典

---

## 代理 API

### AgentPool

代理池管理

```python
from aios.agents import AgentPool

agent_pool = AgentPool(config)

# 创建代理
agent_id = await agent_pool.create_agent(
    role="coder",
    llm_provider="openai",
    llm_model="gpt-4"
)

# 获取代理
agent = await agent_pool.get_agent(agent_id)

# 销毁代理
await agent_pool.destroy_agent(agent_id)

# 获取统计
stats = agent_pool.get_stats()
```

**方法**:

#### `create_agent(role: str, **kwargs) -> str`

创建新代理

**参数**:
- `role` (str): 代理角色 (architect, coder, researcher, debugger, tester)
- `llm_provider` (str, optional): LLM 提供商
- `llm_model` (str, optional): LLM 模型
- `**kwargs`: 其他参数

**返回**: 代理 ID

#### `get_agent(agent_id: str) -> dict | None`

获取代理信息

**参数**:
- `agent_id` (str): 代理 ID

**返回**: 代理信息或 None

#### `destroy_agent(agent_id: str) -> None`

销毁代理

**参数**:
- `agent_id` (str): 代理 ID

#### `get_stats() -> dict`

获取代理池统计

**返回**: 统计字典

---

## LLM API

### LLMFactory

LLM 工厂

```python
from aios.llm import LLMFactory

# 创建 OpenAI 客户端
llm = LLMFactory.create(
    provider="openai",
    api_key="sk-...",
    model="gpt-4"
)

# 聊天
response = await llm.chat([
    {"role": "user", "content": "Hello"}
])

# 流式聊天
async for chunk in llm.stream_chat([
    {"role": "user", "content": "Hello"}
]):
    print(chunk, end="")

# 列出提供商
providers = LLMFactory.list_providers()
```

**方法**:

#### `LLMFactory.create(provider: str, **kwargs) -> BaseLLM`

创建 LLM 客户端

**参数**:
- `provider` (str): 提供商名称 (openai, anthropic, zhipu, deepseek, qwen)
- `api_key` (str): API 密钥
- `model` (str): 模型名称
- `**kwargs`: 其他参数

**返回**: LLM 客户端实例

#### `LLMFactory.list_providers() -> list[str]`

列出支持的提供商

**返回**: 提供商列表

---

### BaseLLM

LLM 基类

**方法**:

#### `chat(messages: list[dict], **kwargs) -> str`

聊天接口

**参数**:
- `messages` (list[dict]): 消息列表
- `temperature` (float, optional): 温度参数 (0.0-1.0)
- `max_tokens` (int, optional): 最大 token 数
- `**kwargs`: 其他参数

**返回**: 响应文本

#### `stream_chat(messages: list[dict], **kwargs) -> AsyncIterator[str]`

流式聊天

**参数**: 同 `chat()`

**返回**: 异步迭代器

---

## 记忆 API

### MemorySystem

记忆系统

```python
from aios.memory import MemorySystem

memory = MemorySystem(
    agent_id="agent_001",
    config=config
)

await memory.initialize()

# 添加短期记忆
await memory.add_short_term(
    role="user",
    content="Hello"
)

# 添加长期记忆
await memory.add_long_term(
    content="重要信息",
    metadata={"category": "knowledge"}
)

# 搜索记忆
results = await memory.search(
    query="Hello",
    memory_type="short_term",
    limit=10
)

# 混合搜索
results = await memory.hybrid_search(
    query="重要信息",
    bm25_weight=0.3,
    vector_weight=0.7,
    limit=10
)
```

**方法**:

#### `initialize() -> None`

初始化记忆系统

#### `add_short_term(role: str, content: str) -> None`

添加短期记忆

**参数**:
- `role` (str): 角色 (user, assistant, system)
- `content` (str): 内容

#### `add_long_term(content: str, metadata: dict) -> None`

添加长期记忆

**参数**:
- `content` (str): 内容
- `metadata` (dict): 元数据

#### `search(query: str, memory_type: str, limit: int = 10) -> list[dict]`

搜索记忆

**参数**:
- `query` (str): 查询文本
- `memory_type` (str): 记忆类型 (short_term, long_term, episodic)
- `limit` (int): 结果数量限制

**返回**: 搜索结果列表

#### `hybrid_search(query: str, bm25_weight: float, vector_weight: float, limit: int) -> list[dict]`

混合搜索

**参数**:
- `query` (str): 查询文本
- `bm25_weight` (float): BM25 权重
- `vector_weight` (float): 向量权重
- `limit` (int): 结果数量限制

**返回**: 搜索结果列表

---

## 技能 API

### SkillSystem

技能系统

```python
from aios.skills import SkillSystem

skills = SkillSystem(
    agent_id="agent_001",
    bundled_path="./bundled_skills",
    custom_path="./custom_skills"
)

await skills.initialize()

# 执行技能
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="ls -la"
)

# 列出技能
skill_list = skills.list_skills()

# 重载技能
await skills.reload_skill("agent_001_bash")
```

**方法**:

#### `initialize() -> None`

初始化技能系统

#### `execute_skill(skill_id: str, **kwargs) -> dict`

执行技能

**参数**:
- `skill_id` (str): 技能 ID
- `**kwargs`: 技能参数

**返回**: 执行结果

#### `list_skills() -> list[dict]`

列出所有技能

**返回**: 技能列表

#### `reload_skill(skill_id: str) -> None`

重载技能

**参数**:
- `skill_id` (str): 技能 ID

---

## 工具 API

### ToolPolicy

工具策略

```python
from aios.tools import ToolPolicy

policy = ToolPolicy(config)

# 检查权限
allowed = await policy.check_permission(
    agent_id="agent_001",
    operation_type="write",
    resource="/path/to/file"
)

# 记录操作
await policy.log_operation(
    agent_id="agent_001",
    operation_type="write",
    resource="/path/to/file",
    success=True
)

# 获取历史
history = await policy.get_history(agent_id="agent_001")
```

**方法**:

#### `check_permission(agent_id: str, operation_type: str, resource: str) -> bool`

检查权限

**参数**:
- `agent_id` (str): 代理 ID
- `operation_type` (str): 操作类型 (read, write, execute, network)
- `resource` (str): 资源路径

**返回**: 是否允许

#### `log_operation(agent_id: str, operation_type: str, resource: str, success: bool) -> None`

记录操作

**参数**:
- `agent_id` (str): 代理 ID
- `operation_type` (str): 操作类型
- `resource` (str): 资源路径
- `success` (bool): 是否成功

#### `get_history(agent_id: str, limit: int = 100) -> list[dict]`

获取操作历史

**参数**:
- `agent_id` (str): 代理 ID
- `limit` (int): 结果数量限制

**返回**: 操作历史列表

---

## 监控 API

### MetricsCollector

指标收集器

```python
from aios.monitoring import MetricsCollector

metrics = MetricsCollector()

# 记录指标
metrics.record_request(
    agent_id="agent_001",
    duration=0.5,
    success=True
)

# 获取统计
stats = metrics.get_stats()

# 导出 Prometheus 格式
prometheus_data = metrics.export_prometheus()
```

**方法**:

#### `record_request(agent_id: str, duration: float, success: bool) -> None`

记录请求

**参数**:
- `agent_id` (str): 代理 ID
- `duration` (float): 持续时间（秒）
- `success` (bool): 是否成功

#### `get_stats() -> dict`

获取统计信息

**返回**: 统计字典

#### `export_prometheus() -> str`

导出 Prometheus 格式

**返回**: Prometheus 格式文本

---

**版本**: 2.0.0  
**更新日期**: 2026-02-12
