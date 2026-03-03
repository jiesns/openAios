# AIOS v2 快速参考

快速查找常用命令、API 和配置。

## 目录

- [CLI 命令](#cli-命令)
- [Python API](#python-api)
- [配置选项](#配置选项)
- [技能操作](#技能操作)
- [事件类型](#事件类型)
- [错误代码](#错误代码)

---

## CLI 命令

### 基础命令

```bash
# 初始化
aios init

# 启动系统
aios start

# 停止系统
aios stop

# 验证配置
aios validate

# 查看信息
aios info

# 运行测试
aios test
```

### 高级选项

```bash
# 指定配置文件
aios start --config config.yaml

# 设置日志级别
aios start --log-level DEBUG

# 后台运行
aios start --daemon

# 强制停止
aios stop --force

# 详细输出
aios validate --verbose

# 查看完整配置
aios info --config

# 查看系统状态
aios info --status
```

---

## Python API

### 导入模块

```python
# 核心模块
from aios.core import load_config, get_event_loop, EventType

# Gateway
from aios.gateway import Gateway

# 代理
from aios.agents import AgentPool, AgentLoop

# LLM
from aios.llm import LLMFactory, Message, MessageRole

# 记忆
from aios.memory import MemorySystem

# 技能
from aios.skills import SkillSystem

# 监控
from aios.monitoring import MetricsCollector, setup_logging
```

### 快速开始

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway

async def main():
    config = load_config("config.yaml")
    gateway = Gateway(config)
    
    await gateway.start()
    session_id = await gateway.create_session("user_001", "coder")
    response = await gateway.send_message(session_id, "Hello!")
    await gateway.stop()

asyncio.run(main())
```

### Gateway API

```python
# 创建 Gateway
gateway = Gateway(config)

# 启动/停止
await gateway.start()
await gateway.stop()

# 创建会话
session_id = await gateway.create_session(
    user_id="user_001",
    agent_role="coder"
)

# 发送消息
response = await gateway.send_message(
    session_id=session_id,
    content="请帮我写代码"
)

# 获取会话信息
session = await gateway.get_session(session_id)

# 关闭会话
await gateway.close_session(session_id)
```

### 代理 API

```python
# 创建代理池
agent_pool = AgentPool(config)

# 创建代理
agent = await agent_pool.create_agent(
    role="coder",
    llm_provider="openai",
    llm_model="gpt-4"
)

# 获取代理
agent = agent_pool.get_agent(agent_id)

# 销毁代理
await agent_pool.destroy_agent(agent_id)

# 列出所有代理
agents = agent_pool.list_agents()
```

### LLM API

```python
# 创建 LLM 客户端
llm = LLMFactory.create(
    provider="openai",
    api_key="sk-your-key",
    model="gpt-4"
)

# 或从配置创建
llm = LLMFactory.create_from_config(config, provider="openai")

# 生成响应
messages = [
    Message(role=MessageRole.SYSTEM, content="你是助手"),
    Message(role=MessageRole.USER, content="你好")
]
response = await llm.complete(messages)

# 流式响应
async for chunk in llm.stream(messages):
    print(chunk, end='', flush=True)

# 列出提供商
providers = LLMFactory.list_providers()
```

### 技能 API

```python
# 初始化技能系统
skills = SkillSystem(
    agent_id="agent_001",
    bundled_path="./bundled_skills"
)
await skills.initialize()

# 执行技能
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="ls -la"
)

# 列出技能
skill_list = skills.list_skills()

# 重新加载技能
await skills.reload_skill(skill_id)

# 卸载技能
await skills.unload_skill(skill_id)
```

### 记忆 API

```python
# 初始化记忆系统
memory = MemorySystem(agent_id="agent_001", config=config)
await memory.initialize()

# 添加短期记忆
await memory.add_short_term(
    role="user",
    content="请帮我写代码"
)

# 添加长期记忆
await memory.add_long_term(
    content="用户偏好使用 Python",
    metadata={"category": "preference"}
)

# 搜索记忆
results = await memory.search(
    query="Python",
    memory_type="long_term",
    limit=5
)

# 混合搜索
results = await memory.hybrid_search(
    query="Python",
    bm25_weight=0.3,
    vector_weight=0.7
)

# 清理记忆
await memory.cleanup(older_than=3600)
```

### 事件 API

```python
# 获取事件循环
event_loop = get_event_loop()

# 注册事件处理器
async def handle_message(event):
    print(f"收到消息: {event.data}")

event_loop.register(EventType.AGENT_MESSAGE, handle_message)

# 发送事件
await event_loop.emit(
    EventType.AGENT_MESSAGE,
    {"content": "Hello"}
)

# 注销事件处理器
event_loop.unregister(EventType.AGENT_MESSAGE, handle_message)
```

### 监控 API

```python
# 获取指标收集器
metrics = MetricsCollector()

# 记录指标
metrics.record_request(agent_id="agent_001", duration=1.5)
metrics.record_error(agent_id="agent_001", error_type="timeout")

# 获取统计信息
stats = metrics.get_stats()
print(f"总请求数: {stats['total_requests']}")
print(f"活跃代理: {stats['active_agents']}")
print(f"平均响应时间: {stats['avg_response_time']}ms")

# 导出 Prometheus 指标
metrics_text = metrics.export_prometheus()
```

---

## 配置选项

### Gateway

```yaml
gateway:
  host: "127.0.0.1"
  port: 18789
  max_connections: 100
  log_level: "INFO"
```

### 代理

```yaml
agents:
  max_concurrent: 10
  workspace_root: "./workspaces"
  roles:
    coder:
      description: "代码实现"
      default_skills: ["code_analysis", "file_system"]
      llm_provider: "openai"
      llm_model: "gpt-4"
```

### API

```yaml
api:
  openai_api_key: ${OPENAI_API_KEY}
  openai_model: "gpt-4"
  anthropic_api_key: ${ANTHROPIC_API_KEY}
  rate_limit: 100
  timeout: 60
```

### 记忆

```yaml
memory:
  embedding_model: "text-embedding-3-small"
  vector_db_path: "./data/chroma"
  similarity_threshold: 0.7
  hybrid_search_weights:
    vector: 0.7
    bm25: 0.3
```

### 技能

```yaml
skills:
  workspace_path: "./workspaces/{agent_id}/skills"
  bundled_path: "./bundled_skills"
  hot_reload: true
  timeout: 30
```

### 工具策略

```yaml
tool_policy:
  default_permission: "read_only"
  policies:
    bash:
      permission_level: "elevated"
      allowed_operations: ["ls", "cat"]
      denied_operations: ["rm", "curl"]
      require_confirmation: true
```

### 监控

```yaml
monitoring:
  enable_prometheus: true
  metrics_port: 9090
  log_file: "./logs/aios.log"
  log_level: "INFO"
```

---

## 技能操作

### bash 技能

```python
# 执行命令
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="ls -la"
)

# 指定工作目录
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="pwd",
    cwd="/path/to/dir"
)

# 设置超时
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="long_command",
    timeout=60
)
```

### file_system 技能

```python
# 读取文件
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="read",
    path="config.yaml"
)

# 写入文件
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="write",
    path="output.txt",
    content="Hello, World!"
)

# 列出目录
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="list",
    path="./src"
)

# 创建目录
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="mkdir",
    path="./new_dir"
)

# 删除文件
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="delete",
    path="./temp.txt"
)

# 获取文件信息
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="info",
    path="./file.txt"
)
```

### web_search 技能

```python
# 搜索
result = await skills.execute_skill(
    skill_id="agent_001_web_search",
    operation="search",
    query="Python asyncio tutorial"
)

# 获取网页
result = await skills.execute_skill(
    skill_id="agent_001_web_search",
    operation="fetch",
    url="https://example.com"
)

# 解析 HTML
result = await skills.execute_skill(
    skill_id="agent_001_web_search",
    operation="parse",
    html="<html>...</html>"
)
```

### code_analysis 技能

```python
# 语法检查
result = await skills.execute_skill(
    skill_id="agent_001_code_analysis",
    operation="syntax",
    code="def hello(): print('Hello')"
)

# 复杂度分析
result = await skills.execute_skill(
    skill_id="agent_001_code_analysis",
    operation="complexity",
    code="def factorial(n): ..."
)

# 代码风格检查
result = await skills.execute_skill(
    skill_id="agent_001_code_analysis",
    operation="style",
    code="def hello():print('Hello')"
)

# 代码指标
result = await skills.execute_skill(
    skill_id="agent_001_code_analysis",
    operation="metrics",
    file_path="./src/main.py"
)
```

### git 技能

```python
# 查看状态
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="status"
)

# 查看日志
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="log",
    limit=10
)

# 查看差异
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="diff"
)

# 添加文件
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="add",
    files="."
)

# 提交
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="commit",
    message="Update files"
)

# 分支管理
result = await skills.execute_skill(
    skill_id="agent_001_git",
    operation="branch",
    action="list"
)
```

---

## 事件类型

```python
from aios.core import EventType

# 系统事件
EventType.SYSTEM_START      # 系统启动
EventType.SYSTEM_STOP       # 系统停止
EventType.SYSTEM_ERROR      # 系统错误

# 代理事件
EventType.AGENT_CREATE      # 代理创建
EventType.AGENT_DESTROY     # 代理销毁
EventType.AGENT_MESSAGE     # 代理消息
EventType.AGENT_RESPONSE    # 代理响应

# 会话事件
EventType.SESSION_CREATE    # 会话创建
EventType.SESSION_CLOSE     # 会话关闭

# 技能事件
EventType.SKILL_EXECUTE     # 技能执行
EventType.SKILL_COMPLETE    # 技能完成
EventType.SKILL_ERROR       # 技能错误
```

---

## 错误代码

### 系统错误 (1xxx)

- `1001` - 配置错误
- `1002` - 初始化失败
- `1003` - 启动失败
- `1004` - 停止失败

### API 错误 (2xxx)

- `2001` - API 密钥无效
- `2002` - API 调用失败
- `2003` - 速率限制
- `2004` - 超时

### 代理错误 (3xxx)

- `3001` - 代理创建失败
- `3002` - 代理不存在
- `3003` - 代理繁忙
- `3004` - 代理错误

### 技能错误 (4xxx)

- `4001` - 技能不存在
- `4002` - 技能执行失败
- `4003` - 权限不足
- `4004` - 参数错误

### 记忆错误 (5xxx)

- `5001` - 记忆初始化失败
- `5002` - 记忆搜索失败
- `5003` - 记忆存储失败
- `5004` - 记忆清理失败

---

## 环境变量

### API 密钥

```bash
OPENAI_API_KEY=sk-your-key
ANTHROPIC_API_KEY=sk-ant-your-key
ZHIPU_API_KEY=your-key
DEEPSEEK_API_KEY=your-key
QWEN_API_KEY=your-key
```

### 系统配置

```bash
AIOS_CONFIG=config.yaml
AIOS_LOG_LEVEL=INFO
AIOS_GATEWAY_PORT=18789
AIOS_GATEWAY_HOST=127.0.0.1
```

### 路径配置

```bash
AIOS_DATA_DIR=./data
AIOS_LOG_DIR=./logs
AIOS_WORKSPACE_DIR=./workspaces
```

---

## 常用代码片段

### 完整示例

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway
from aios.skills import SkillSystem

async def main():
    # 加载配置
    config = load_config("config.yaml")
    
    # 创建 Gateway
    gateway = Gateway(config)
    await gateway.start()
    
    # 创建会话
    session_id = await gateway.create_session("user_001", "coder")
    
    # 初始化技能
    skills = SkillSystem("agent_001", "./bundled_skills")
    await skills.initialize()
    
    # 读取文件
    file_result = await skills.execute_skill(
        skill_id="agent_001_file_system",
        operation="read",
        path="config.yaml"
    )
    
    # 发送给代理分析
    response = await gateway.send_message(
        session_id=session_id,
        content=f"请分析这个配置文件:\n{file_result['content']}"
    )
    
    print(response["content"])
    
    # 清理
    await gateway.stop()

asyncio.run(main())
```

### 错误处理

```python
try:
    result = await skills.execute_skill(...)
    if not result["success"]:
        print(f"技能执行失败: {result['error']}")
except TimeoutError:
    print("技能执行超时")
except PermissionError:
    print("权限不足")
except Exception as e:
    print(f"未知错误: {e}")
```

### 日志记录

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('aios.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info("系统启动")
```

---

## 更多资源

- [用户指南](user-guide.md) - 完整使用指南
- [API 参考](api-reference.md) - 详细 API 文档
- [FAQ](FAQ.md) - 常见问题解答
- [示例代码](../examples/) - 更多示例

---

**最后更新**: 2026-02-12
**版本**: 2.0.0
