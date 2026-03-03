# AIOS v2 用户指南

欢迎使用 AIOS v2！本指南将帮助你快速上手并充分利用 AIOS v2 的强大功能。

## 目录

1. [简介](#简介)
2. [安装](#安装)
3. [快速开始](#快速开始)
4. [基础使用](#基础使用)
5. [配置详解](#配置详解)
6. [使用代理](#使用代理)
7. [技能系统](#技能系统)
8. [LLM 提供商](#llm-提供商)
9. [记忆系统](#记忆系统)
10. [CLI 工具](#cli-工具)
11. [实战示例](#实战示例)
12. [常见问题](#常见问题)
13. [故障排查](#故障排查)

---

## 简介

AIOS v2 是新一代 AI 代理操作系统，采用 Gateway 架构设计，为多代理协同工作提供统一的控制平面。

### 核心特性

- **🏗️ Gateway 架构**: 统一的控制平面管理所有代理和会话
- **🤖 多代理协同**: 5 种专业化角色（架构师、编码者、研究员、调试器、测试员）
- **⚡ 事件驱动**: 异步执行，支持流式响应和实时通信
- **🧠 混合记忆系统**: 短期、长期、情景记忆，支持向量检索和 BM25 搜索
- **🔧 动态技能系统**: 5 个内置技能，支持热重载和自定义扩展
- **🌐 多 LLM 支持**: OpenAI、Anthropic、智谱 AI、DeepSeek、通义千问
- **🔒 安全控制**: 4 级权限系统，沙箱执行，操作审计
- **📊 监控和日志**: Prometheus 指标，多级别日志，性能监控

### 适用场景

- **软件开发**: 代码生成、重构、审查、测试
- **系统设计**: 架构规划、技术选型、方案评估
- **问题诊断**: Bug 分析、性能优化、故障排查
- **信息研究**: 技术调研、文档编写、知识管理
- **自动化任务**: 批处理、数据处理、系统维护

---

## 安装

### 系统要求

- **Python**: 3.11 或更高版本
- **内存**: 至少 4GB RAM（推荐 8GB）
- **存储**: 至少 1GB 可用空间
- **网络**: 稳定的互联网连接（用于 LLM API 调用）
- **操作系统**: Windows、Linux、macOS

### 方法 1: 使用 pip 安装（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/your-org/aios-v2.git
cd aios-v2

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 4. 安装 AIOS v2
pip install -e .

# 5. 验证安装
aios --version
```

### 方法 2: 使用 Poetry 安装

```bash
# 1. 安装 Poetry（如果还没有）
curl -sSL https://install.python-poetry.org | python3 -

# 2. 克隆项目
git clone https://github.com/your-org/aios-v2.git
cd aios-v2

# 3. 安装依赖
poetry install

# 4. 激活虚拟环境
poetry shell

# 5. 验证安装
aios --version
```

### 可选依赖

根据需要安装特定 LLM 提供商的依赖：

```bash
# 智谱 AI
pip install "aios-v2[zhipu]"

# 通义千问
pip install "aios-v2[qwen]"

# 安装所有 LLM 提供商
pip install "aios-v2[all-llm]"
```

### 验证安装

```bash
# 运行测试套件
python run_all_tests.py

# 应该看到：
# ✅ 12/12 模块导入成功
# ✅ 5/5 技能导入成功
# ✅ 5/5 LLM 提供商注册成功
```

---

## 快速开始

### 5 分钟快速体验

#### 1. 创建配置文件

```bash
# 复制示例配置
cp config.example.yaml config.yaml
```

#### 2. 设置 API 密钥

编辑 `config.yaml`，添加至少一个 LLM 提供商的 API 密钥：

```yaml
api:
  # 选择一个或多个提供商
  openai_api_key: "sk-your-openai-key"
  # anthropic_api_key: "sk-ant-your-anthropic-key"
  # zhipu_api_key: "your-zhipu-key"
```

或使用环境变量：

```bash
# Windows
set OPENAI_API_KEY=sk-your-key

# Linux/Mac
export OPENAI_API_KEY=sk-your-key
```

#### 3. 验证配置

```bash
aios validate
```

输出示例：
```
✅ 配置文件格式正确
✅ API 密钥已设置
✅ 所有必需目录已创建
✅ 配置验证通过
```

#### 4. 查看系统信息

```bash
aios info
```

输出示例：
```
AIOS v2 系统信息
================
版本: 2.0.0
Python: 3.11.0
核心模块: 12 个
内置技能: 5 个
LLM 提供商: 5 个
配置文件: config.yaml
数据目录: ./data
```

#### 5. 启动系统

```bash
aios start
```

输出示例：
```
🚀 AIOS v2 启动中...
✅ 配置加载成功
✅ 数据库初始化完成
✅ Gateway 启动成功 (ws://127.0.0.1:18789)
✅ 5 个内置技能已加载
✅ 系统就绪，等待连接...
```

---

## 基础使用

### 使用 Python API

#### 示例 1: 创建简单会话

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway

async def main():
    # 加载配置
    config = load_config("config.yaml")
    
    # 创建 Gateway
    gateway = Gateway(config)
    
    # 启动系统
    await gateway.start()
    
    # 创建会话
    session_id = await gateway.create_session(
        user_id="user_001",
        agent_role="coder"
    )
    
    # 发送消息
    response = await gateway.send_message(
        session_id=session_id,
        content="请帮我写一个快速排序函数"
    )
    
    print(f"代理回复: {response['content']}")
    
    # 停止系统
    await gateway.stop()

if __name__ == "__main__":
    asyncio.run(main())
```

#### 示例 2: 使用技能

```python
import asyncio
from aios.skills import SkillSystem

async def main():
    # 初始化技能系统
    skills = SkillSystem(
        agent_id="agent_001",
        bundled_path="./bundled_skills"
    )
    
    await skills.initialize()
    
    # 读取文件
    result = await skills.execute_skill(
        skill_id="agent_001_file_system",
        operation="read",
        path="config.yaml"
    )
    
    if result["success"]:
        print(f"文件内容:\n{result['content']}")
    
    # 执行命令
    result = await skills.execute_skill(
        skill_id="agent_001_bash",
        command="ls -la"
    )
    
    if result["success"]:
        print(f"命令输出:\n{result['output']}")

if __name__ == "__main__":
    asyncio.run(main())
```

#### 示例 3: 使用 LLM

```python
import asyncio
from aios.core import load_config
from aios.llm import LLMFactory, Message, MessageRole

async def main():
    # 加载配置
    config = load_config("config.yaml")
    
    # 创建 LLM 客户端
    llm = LLMFactory.create_from_config(config, provider="openai")
    
    # 构建消息
    messages = [
        Message(
            role=MessageRole.SYSTEM,
            content="你是一个专业的 Python 开发者"
        ),
        Message(
            role=MessageRole.USER,
            content="请解释什么是装饰器"
        )
    ]
    
    # 生成响应
    response = await llm.complete(messages)
    
    print(f"回复: {response.content}")
    print(f"使用 tokens: {response.usage}")

if __name__ == "__main__":
    asyncio.run(main())
```

### 使用 WebSocket 客户端

```python
import asyncio
import websockets
import json

async def chat():
    uri = "ws://localhost:18789"
    
    async with websockets.connect(uri) as websocket:
        # 创建会话
        await websocket.send(json.dumps({
            "type": "create_session",
            "user_id": "user_001",
            "agent_role": "coder"
        }))
        
        session_response = await websocket.recv()
        session_data = json.loads(session_response)
        session_id = session_data["session_id"]
        
        # 发送消息
        await websocket.send(json.dumps({
            "type": "message",
            "session_id": session_id,
            "content": "请帮我写一个二分查找函数"
        }))
        
        # 接收响应（支持流式）
        async for message in websocket:
            data = json.loads(message)
            
            if data["type"] == "response":
                print(f"代理: {data['content']}")
            elif data["type"] == "stream":
                print(data['chunk'], end='', flush=True)
            elif data["type"] == "done":
                break

asyncio.run(chat())
```

---

## 配置详解

### 配置文件结构

AIOS v2 使用 YAML 格式的配置文件，支持环境变量替换。

#### Gateway 配置

```yaml
gateway:
  host: "127.0.0.1"        # 监听地址
  port: 18789              # 监听端口
  max_connections: 100     # 最大连接数
  log_level: "INFO"        # 日志级别: DEBUG, INFO, WARNING, ERROR
```

#### 代理配置

```yaml
agents:
  max_concurrent: 10       # 最大并发代理数
  workspace_root: "./workspaces"  # 工作空间根目录
  
  roles:
    # 架构师角色
    architect:
      description: "系统设计和任务分解"
      default_skills:
        - code_analysis
        - file_system
      llm_provider: "openai"  # 可选：指定 LLM 提供商
      llm_model: "gpt-4"      # 可选：指定模型
    
    # 编码者角色
    coder:
      description: "代码实现和重构"
      default_skills:
        - code_analysis
        - file_system
        - git
      llm_provider: "anthropic"
      llm_model: "claude-3-5-sonnet-20241022"
    
    # 研究员角色
    researcher:
      description: "信息研究和分析"
      default_skills:
        - web_search
        - file_system
    
    # 调试器角色
    debugger:
      description: "问题诊断和修复"
      default_skills:
        - code_analysis
        - bash
        - git
    
    # 测试员角色
    tester:
      description: "测试设计和执行"
      default_skills:
        - bash
        - file_system
        - code_analysis
```

#### LLM API 配置

```yaml
api:
  # OpenAI (GPT-4, GPT-3.5 等)
  openai_api_key: ${OPENAI_API_KEY}
  openai_base_url: "https://api.openai.com/v1"  # 可选
  openai_model: "gpt-4"  # 默认模型
  
  # Anthropic (Claude 系列)
  anthropic_api_key: ${ANTHROPIC_API_KEY}
  anthropic_model: "claude-3-5-sonnet-20241022"
  
  # 智谱 AI (GLM-4 等)
  zhipu_api_key: ${ZHIPU_API_KEY}
  zhipu_model: "glm-4"
  
  # DeepSeek (DeepSeek-V2 等)
  deepseek_api_key: ${DEEPSEEK_API_KEY}
  deepseek_base_url: "https://api.deepseek.com/v1"
  deepseek_model: "deepseek-chat"
  
  # 通义千问 (Qwen 系列)
  qwen_api_key: ${QWEN_API_KEY}
  qwen_model: "qwen-max"
  
  # 通用配置
  rate_limit: 100          # 每分钟请求数
  timeout: 60              # 请求超时（秒）
  max_retries: 3           # 最大重试次数
```

#### 记忆系统配置

```yaml
memory:
  # 向量嵌入模型
  embedding_model: "text-embedding-3-small"
  
  # 向量数据库路径
  vector_db_path: "./data/chroma"
  
  # 相似度阈值（0-1）
  similarity_threshold: 0.7
  
  # 混合搜索权重
  hybrid_search_weights:
    vector: 0.7            # 向量搜索权重
    bm25: 0.3              # BM25 搜索权重
  
  # 短期记忆配置
  short_term:
    max_messages: 50       # 最大消息数
    ttl: 3600              # 生存时间（秒）
  
  # 长期记忆配置
  long_term:
    enabled: true
    max_entries: 10000     # 最大条目数
    auto_summarize: true   # 自动摘要
```

#### 技能系统配置

```yaml
skills:
  # 工作空间技能路径（支持 {agent_id} 占位符）
  workspace_path: "./workspaces/{agent_id}/skills"
  
  # 用户技能路径
  user_path: "~/.aios/skills"
  
  # 内置技能路径
  bundled_path: "./bundled_skills"
  
  # 热重载
  hot_reload: true
  
  # 技能超时（秒）
  timeout: 30
```

#### 工具策略配置

```yaml
tool_policy:
  # 默认权限级别: read_only, safe_write, elevated, unrestricted
  default_permission: "read_only"
  
  # 各技能的策略
  policies:
    bash:
      permission_level: "elevated"
      allowed_operations: ["ls", "cat", "grep", "pwd", "echo"]
      denied_operations: ["rm", "curl", "wget", "sudo"]
      require_confirmation: true
      sandbox_enabled: true
      timeout: 30
    
    file_system:
      permission_level: "safe_write"
      allowed_operations: ["read", "write", "list", "mkdir"]
      denied_operations: ["delete"]
      require_confirmation: false
      sandbox_enabled: true
      max_file_size: 10485760  # 10MB
    
    web_search:
      permission_level: "read_only"
      allowed_domains: ["*.github.com", "*.stackoverflow.com"]
      denied_domains: []
      require_confirmation: false
      timeout: 10
    
    code_analysis:
      permission_level: "read_only"
      require_confirmation: false
      timeout: 60
    
    git:
      permission_level: "safe_write"
      allowed_operations: ["status", "log", "diff", "add", "commit"]
      denied_operations: ["push", "pull", "reset --hard"]
      require_confirmation: true
```

#### 心跳系统配置

```yaml
heartbeat:
  enabled: true
  interval: 1800           # 心跳间隔（秒），30 分钟
  
  # 活跃时间段
  active_hours:
    start: "08:00"
    end: "22:00"
  
  # 检查清单文件
  checklist_file: "HEARTBEAT.md"
  
  # 自动报告
  auto_report: true
```

#### 监控配置

```yaml
monitoring:
  # Prometheus 指标
  enable_prometheus: true
  metrics_port: 9090
  
  # 日志配置
  log_file: "./logs/aios.log"
  log_level: "INFO"        # DEBUG, INFO, WARNING, ERROR, CRITICAL
  log_rotation: "daily"    # daily, weekly, size
  log_retention: 7         # 保留天数
  log_max_size: 10485760   # 最大文件大小（字节）
  
  # 性能监控
  enable_profiling: false
  profile_output: "./logs/profile.prof"
```

#### 持久化配置

```yaml
persistence:
  # 数据库路径
  db_path: "./data/aios.db"
  
  # 备份配置
  backup_enabled: true
  backup_interval: 3600    # 备份间隔（秒），1 小时
  backup_retention: 24     # 保留备份数量
  backup_path: "./data/backups"
  
  # 数据压缩
  enable_compression: true
```

### 环境变量

所有配置项都可以通过环境变量覆盖：

```bash
# Windows
set AIOS_GATEWAY_PORT=8080
set AIOS_LOG_LEVEL=DEBUG
set OPENAI_API_KEY=sk-your-key

# Linux/Mac
export AIOS_GATEWAY_PORT=8080
export AIOS_LOG_LEVEL=DEBUG
export OPENAI_API_KEY=sk-your-key
```

环境变量命名规则：
- 前缀: `AIOS_`
- 层级: 使用下划线分隔
- 大写: 全部大写

示例：
- `gateway.port` → `AIOS_GATEWAY_PORT`
- `agents.max_concurrent` → `AIOS_AGENTS_MAX_CONCURRENT`
- `api.openai_api_key` → `OPENAI_API_KEY`（特殊情况）

### 配置验证

使用 CLI 工具验证配置：

```bash
# 验证配置文件
aios validate

# 验证特定配置项
aios validate --section gateway
aios validate --section api

# 显示完整配置（包括默认值）
aios info --config
```

---

## 使用代理

### 代理角色

AIOS v2 提供 5 种专业化代理角色：

1. **架构师 (Architect)**
   - 系统设计和架构规划
   - 技术选型和方案评估
   - 默认技能: code_analysis, file_system

2. **编码者 (Coder)**
   - 代码实现和重构
   - 代码审查和优化
   - 默认技能: code_analysis, file_system, git

3. **研究员 (Researcher)**
   - 信息收集和分析
   - 技术调研和文档编写
   - 默认技能: web_search, file_system

4. **调试器 (Debugger)**
   - 问题诊断和修复
   - 性能分析和优化
   - 默认技能: code_analysis, bash, git

5. **测试员 (Tester)**
   - 测试用例设计和执行
   - 质量保证和验证
   - 默认技能: bash, file_system, code_analysis

### 创建会话

```python
from aios.core import SessionManager
from aios.agents import AgentPool

# 创建会话管理器
session_mgr = SessionManager()

# 创建代理池
agent_pool = AgentPool(config)

# 创建新会话
session_id = await session_mgr.create_session(
    user_id="user_001",
    agent_role="coder"
)

# 发送消息
response = await session_mgr.send_message(
    session_id=session_id,
    content="请帮我重构这个函数"
)
```

### 多代理协同

```python
# 创建多个代理协同工作
architect_session = await session_mgr.create_session(
    user_id="user_001",
    agent_role="architect"
)

coder_session = await session_mgr.create_session(
    user_id="user_001",
    agent_role="coder"
)

# 架构师设计方案
design = await session_mgr.send_message(
    session_id=architect_session,
    content="设计一个用户认证系统"
)

# 编码者实现代码
code = await session_mgr.send_message(
    session_id=coder_session,
    content=f"根据以下设计实现代码：\n{design}"
)
```

---

## 技能系统

### 内置技能

AIOS v2 提供 5 个内置技能：

1. **bash** - 执行 Bash 命令
2. **file_system** - 文件系统操作
3. **web_search** - 网络搜索和网页获取
4. **code_analysis** - 代码分析和检查
5. **git** - Git 版本控制操作

### 使用技能

```python
from aios.skills import SkillSystem

# 初始化技能系统
skills = SkillSystem(
    agent_id="agent_001",
    bundled_path="./bundled_skills"
)

await skills.initialize()

# 执行文件系统技能
result = await skills.execute_skill(
    skill_id="agent_001_file_system",
    operation="read",
    path="config.yaml"
)

# 执行代码分析技能
result = await skills.execute_skill(
    skill_id="agent_001_code_analysis",
    operation="check_syntax",
    code="def hello(): print('Hello')"
)
```

### 开发自定义技能

创建 `custom_skills/my_skill/my_skill.py`:

```python
"""自定义技能示例"""

METADATA = {
    "name": "my_skill",
    "version": "1.0.0",
    "description": "我的自定义技能",
    "author": "Your Name"
}

async def skill(operation: str, **kwargs) -> dict:
    """
    技能主函数
    
    Args:
        operation: 操作类型
        **kwargs: 其他参数
        
    Returns:
        执行结果
    """
    if operation == "hello":
        name = kwargs.get("name", "World")
        return {
            "success": True,
            "message": f"Hello, {name}!"
        }
    
    return {
        "success": False,
        "error": f"未知操作: {operation}"
    }
```

创建 `custom_skills/my_skill/SKILL.md`:

```markdown
# My Skill

## 描述
这是一个示例自定义技能。

## 功能
- hello: 打招呼

## 使用示例
\`\`\`python
result = await skills.execute_skill(
    skill_id="agent_001_my_skill",
    operation="hello",
    name="Alice"
)
\`\`\`
```

---

## 记忆系统

### 记忆类型

1. **短期记忆**: 当前会话的消息历史
2. **长期记忆**: 持久化的重要信息
3. **情景记忆**: 特定任务或项目的上下文

### 使用记忆

```python
from aios.memory import MemorySystem

# 初始化记忆系统
memory = MemorySystem(
    agent_id="agent_001",
    config=config
)

await memory.initialize()

# 添加短期记忆
await memory.add_short_term(
    role="user",
    content="请帮我实现一个排序算法"
)

# 添加长期记忆
await memory.add_long_term(
    content="用户偏好使用快速排序算法",
    metadata={"category": "preference"}
)

# 搜索记忆
results = await memory.search(
    query="排序算法",
    memory_type="long_term",
    limit=5
)
```

### 混合搜索

记忆系统使用 BM25 + 向量搜索的混合方式：

```python
# 混合搜索（BM25 + Vector）
results = await memory.hybrid_search(
    query="如何优化数据库查询",
    bm25_weight=0.3,
    vector_weight=0.7,
    limit=10
)
```

---

## 常见问题

### Q: 如何切换 LLM 提供商？

A: 在配置文件中修改 `api` 部分，或在创建代理时指定：

```python
agent = await agent_pool.create_agent(
    role="coder",
    llm_provider="anthropic",
    llm_model="claude-3-5-sonnet-20241022"
)
```

### Q: 如何限制代理的权限？

A: 在配置文件中设置工具策略：

```yaml
tool_policy:
  default_permission: "read"
  role_permissions:
    coder:
      - "read"
      - "write"
    researcher:
      - "read"
      - "network"
```

### Q: 如何监控系统状态？

A: 使用心跳系统和监控指标：

```python
from aios.monitoring import MetricsCollector

metrics = MetricsCollector()

# 获取系统指标
stats = metrics.get_stats()
print(f"活跃代理: {stats['active_agents']}")
print(f"总请求数: {stats['total_requests']}")
```

### Q: 如何备份和恢复数据？

A: 数据存储在 `data/` 目录：

```bash
# 备份
tar -czf aios-backup.tar.gz data/

# 恢复
tar -xzf aios-backup.tar.gz
```

### Q: 如何调试技能？

A: 启用调试日志：

```yaml
monitoring:
  log_level: "DEBUG"
```

或在代码中：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 下一步

- 阅读 [开发者文档](developer-guide.md) 了解架构细节
- 查看 [API 参考](api-reference.md) 了解完整 API
- 参考 [配置指南](configuration.md) 进行高级配置

---

**版本**: 2.0.0  
**更新日期**: 2026-02-12


## CLI 工具

AIOS v2 提供了强大的命令行工具，方便日常使用和管理。

### 可用命令

#### aios init

初始化 AIOS v2 配置和数据目录。

```bash
# 基础初始化
aios init

# 指定配置文件
aios init --config custom-config.yaml

# 交互式初始化
aios init --interactive
```

输出示例：
```
🚀 初始化 AIOS v2...
✅ 创建配置文件: config.yaml
✅ 创建数据目录: ./data
✅ 创建日志目录: ./logs
✅ 创建工作空间: ./workspaces
✅ 初始化完成！

下一步:
1. 编辑 config.yaml 添加 API 密钥
2. 运行 'aios validate' 验证配置
3. 运行 'aios start' 启动系统
```

#### aios start

启动 AIOS v2 系统。

```bash
# 启动系统
aios start

# 指定配置文件
aios start --config config.yaml

# 后台运行
aios start --daemon

# 指定日志级别
aios start --log-level DEBUG
```

#### aios stop

停止运行中的 AIOS v2 系统。

```bash
# 停止系统
aios stop

# 强制停止
aios stop --force
```

#### aios validate

验证配置文件。

```bash
# 验证默认配置
aios validate

# 验证指定配置
aios validate --config config.yaml

# 详细输出
aios validate --verbose

# 只验证特定部分
aios validate --section gateway
aios validate --section api
```

#### aios info

显示系统信息。

```bash
# 显示基本信息
aios info

# 显示完整配置
aios info --config

# 显示系统状态
aios info --status

# 显示统计信息
aios info --stats
```

输出示例：
```
AIOS v2 系统信息
================
版本: 2.0.0
Python: 3.11.0
安装路径: /path/to/aios-v2

核心模块: 12 个
  ✅ core
  ✅ db
  ✅ gateway
  ✅ agents
  ✅ llm
  ✅ memory
  ✅ skills
  ✅ tools
  ✅ tasks
  ✅ heartbeat
  ✅ monitoring
  ✅ cli

内置技能: 5 个
  ✅ bash (v1.0.0)
  ✅ file_system (v1.0.0)
  ✅ web_search (v1.0.0)
  ✅ code_analysis (v1.0.0)
  ✅ git (v1.0.0)

LLM 提供商: 5 个
  ✅ openai
  ✅ anthropic
  ✅ zhipu
  ✅ deepseek
  ✅ qwen

配置文件: config.yaml
数据目录: ./data
日志目录: ./logs
```

#### aios test

运行测试套件。

```bash
# 运行所有测试
aios test

# 运行特定测试
aios test --module imports
aios test --module skills
aios test --module llm

# 详细输出
aios test --verbose
```

### 高级用法

#### 使用配置文件

```bash
# 创建多个配置文件
cp config.example.yaml config-dev.yaml
cp config.example.yaml config-prod.yaml

# 使用不同配置启动
aios start --config config-dev.yaml
aios start --config config-prod.yaml
```

#### 环境变量

```bash
# 设置环境变量
export AIOS_CONFIG=config-prod.yaml
export AIOS_LOG_LEVEL=DEBUG

# 启动时会自动使用环境变量
aios start
```

#### 日志查看

```bash
# 实时查看日志
tail -f logs/aios.log

# 查看错误日志
grep ERROR logs/aios.log

# 查看特定代理的日志
grep "agent_001" logs/aios.log
```

---

## LLM 提供商

AIOS v2 支持 5 个主流 LLM 提供商，可以根据需求选择使用。

### OpenAI

支持 GPT-4、GPT-3.5 等模型。

#### 配置

```yaml
api:
  openai_api_key: "sk-your-key"
  openai_base_url: "https://api.openai.com/v1"  # 可选
  openai_model: "gpt-4"  # 默认模型
```

#### 可用模型

- `gpt-4` - 最强大的模型
- `gpt-4-turbo` - 更快的 GPT-4
- `gpt-3.5-turbo` - 快速且经济
- `gpt-3.5-turbo-16k` - 更大上下文

#### 使用示例

```python
from aios.llm import LLMFactory

llm = LLMFactory.create(
    provider="openai",
    api_key="sk-your-key",
    model="gpt-4"
)

response = await llm.complete(messages)
```

### Anthropic

支持 Claude 系列模型。

#### 配置

```yaml
api:
  anthropic_api_key: "sk-ant-your-key"
  anthropic_model: "claude-3-5-sonnet-20241022"
```

#### 可用模型

- `claude-3-5-sonnet-20241022` - 最新最强
- `claude-3-opus-20240229` - 最强大
- `claude-3-sonnet-20240229` - 平衡性能
- `claude-3-haiku-20240307` - 快速响应

#### 使用示例

```python
llm = LLMFactory.create(
    provider="anthropic",
    api_key="sk-ant-your-key",
    model="claude-3-5-sonnet-20241022"
)
```

### 智谱 AI

支持 GLM-4 等国产模型。

#### 配置

```yaml
api:
  zhipu_api_key: "your-key"
  zhipu_model: "glm-4"
```

#### 安装依赖

```bash
pip install "aios-v2[zhipu]"
```

#### 可用模型

- `glm-4` - 最新模型
- `glm-4-air` - 轻量版本
- `glm-3-turbo` - 快速版本

### DeepSeek

支持 DeepSeek-V2 等模型。

#### 配置

```yaml
api:
  deepseek_api_key: "your-key"
  deepseek_base_url: "https://api.deepseek.com/v1"
  deepseek_model: "deepseek-chat"
```

#### 可用模型

- `deepseek-chat` - 对话模型
- `deepseek-coder` - 代码专用

### 通义千问

支持 Qwen 系列模型。

#### 配置

```yaml
api:
  qwen_api_key: "your-key"
  qwen_model: "qwen-max"
```

#### 安装依赖

```bash
pip install "aios-v2[qwen]"
```

#### 可用模型

- `qwen-max` - 最强模型
- `qwen-plus` - 平衡版本
- `qwen-turbo` - 快速版本

### 切换提供商

#### 在配置中指定

```yaml
agents:
  roles:
    coder:
      llm_provider: "anthropic"
      llm_model: "claude-3-5-sonnet-20241022"
```

#### 在代码中指定

```python
# 创建代理时指定
agent = await agent_pool.create_agent(
    role="coder",
    llm_provider="anthropic",
    llm_model="claude-3-5-sonnet-20241022"
)

# 或直接创建 LLM 客户端
llm = LLMFactory.create(
    provider="anthropic",
    api_key="sk-ant-your-key"
)
```

### 成本优化

#### 使用不同模型

```python
# 简单任务使用便宜的模型
simple_llm = LLMFactory.create(
    provider="openai",
    model="gpt-3.5-turbo"
)

# 复杂任务使用强大的模型
complex_llm = LLMFactory.create(
    provider="openai",
    model="gpt-4"
)
```

#### 设置速率限制

```yaml
api:
  rate_limit: 100  # 每分钟最多 100 次请求
  timeout: 60      # 60 秒超时
```

---

## 实战示例

### 示例 1: 代码审查助手

创建一个自动代码审查助手。

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway
from aios.skills import SkillSystem

async def code_review_assistant():
    """代码审查助手"""
    
    # 加载配置
    config = load_config("config.yaml")
    
    # 创建 Gateway
    gateway = Gateway(config)
    await gateway.start()
    
    # 创建代理（使用 coder 角色）
    session_id = await gateway.create_session(
        user_id="reviewer_001",
        agent_role="coder"
    )
    
    # 初始化技能系统
    skills = SkillSystem(
        agent_id="reviewer_001",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    # 读取代码文件
    code_result = await skills.execute_skill(
        skill_id="reviewer_001_file_system",
        operation="read",
        path="src/main.py"
    )
    
    if not code_result["success"]:
        print(f"读取文件失败: {code_result['error']}")
        return
    
    code_content = code_result["content"]
    
    # 使用代码分析技能检查语法
    syntax_result = await skills.execute_skill(
        skill_id="reviewer_001_code_analysis",
        operation="syntax",
        code=code_content
    )
    
    # 检查代码风格
    style_result = await skills.execute_skill(
        skill_id="reviewer_001_code_analysis",
        operation="style",
        code=code_content
    )
    
    # 分析代码复杂度
    complexity_result = await skills.execute_skill(
        skill_id="reviewer_001_code_analysis",
        operation="complexity",
        code=code_content
    )
    
    # 让 LLM 进行深度审查
    review_prompt = f"""
    请审查以下代码，提供改进建议：
    
    代码:
    ```python
    {code_content}
    ```
    
    语法检查结果: {syntax_result}
    风格检查结果: {style_result}
    复杂度分析: {complexity_result}
    
    请提供：
    1. 代码质量评分（1-10）
    2. 主要问题和改进建议
    3. 最佳实践建议
    """
    
    response = await gateway.send_message(
        session_id=session_id,
        content=review_prompt
    )
    
    print("="*60)
    print("代码审查报告")
    print("="*60)
    print(response["content"])
    print("="*60)
    
    # 停止系统
    await gateway.stop()

if __name__ == "__main__":
    asyncio.run(code_review_assistant())
```

### 示例 2: 自动化测试生成器

生成单元测试代码。

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway
from aios.skills import SkillSystem

async def test_generator():
    """自动化测试生成器"""
    
    config = load_config("config.yaml")
    gateway = Gateway(config)
    await gateway.start()
    
    # 使用 tester 角色
    session_id = await gateway.create_session(
        user_id="tester_001",
        agent_role="tester"
    )
    
    skills = SkillSystem(
        agent_id="tester_001",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    # 读取源代码
    code_result = await skills.execute_skill(
        skill_id="tester_001_file_system",
        operation="read",
        path="src/utils.py"
    )
    
    code_content = code_result["content"]
    
    # 让 LLM 生成测试
    test_prompt = f"""
    请为以下代码生成完整的单元测试：
    
    ```python
    {code_content}
    ```
    
    要求：
    1. 使用 pytest 框架
    2. 覆盖所有函数
    3. 包含边界情况测试
    4. 包含异常处理测试
    5. 添加详细的测试文档
    """
    
    response = await gateway.send_message(
        session_id=session_id,
        content=test_prompt
    )
    
    test_code = response["content"]
    
    # 保存测试文件
    save_result = await skills.execute_skill(
        skill_id="tester_001_file_system",
        operation="write",
        path="tests/test_utils.py",
        content=test_code
    )
    
    if save_result["success"]:
        print("✅ 测试文件已生成: tests/test_utils.py")
        
        # 运行测试
        test_result = await skills.execute_skill(
            skill_id="tester_001_bash",
            command="pytest tests/test_utils.py -v"
        )
        
        print("\n测试结果:")
        print(test_result["output"])
    
    await gateway.stop()

if __name__ == "__main__":
    asyncio.run(test_generator())
```

### 示例 3: 技术文档生成器

自动生成项目文档。

```python
import asyncio
from aios.core import load_config
from aios.gateway import Gateway
from aios.skills import SkillSystem

async def doc_generator():
    """技术文档生成器"""
    
    config = load_config("config.yaml")
    gateway = Gateway(config)
    await gateway.start()
    
    # 使用 researcher 角色
    session_id = await gateway.create_session(
        user_id="doc_writer_001",
        agent_role="researcher"
    )
    
    skills = SkillSystem(
        agent_id="doc_writer_001",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    # 列出项目文件
    files_result = await skills.execute_skill(
        skill_id="doc_writer_001_file_system",
        operation="list",
        path="src"
    )
    
    # 分析项目结构
    structure_prompt = f"""
    项目文件列表:
    {files_result['files']}
    
    请分析项目结构并生成：
    1. 项目概述
    2. 目录结构说明
    3. 主要模块介绍
    4. 使用指南
    """
    
    response = await gateway.send_message(
        session_id=session_id,
        content=structure_prompt
    )
    
    # 保存文档
    doc_result = await skills.execute_skill(
        skill_id="doc_writer_001_file_system",
        operation="write",
        path="docs/PROJECT_STRUCTURE.md",
        content=response["content"]
    )
    
    if doc_result["success"]:
        print("✅ 文档已生成: docs/PROJECT_STRUCTURE.md")
    
    await gateway.stop()

if __name__ == "__main__":
    asyncio.run(doc_generator())
```

### 示例 4: Git 工作流自动化

自动化 Git 操作。

```python
import asyncio
from aios.skills import SkillSystem

async def git_workflow():
    """Git 工作流自动化"""
    
    skills = SkillSystem(
        agent_id="git_bot_001",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    # 检查状态
    status = await skills.execute_skill(
        skill_id="git_bot_001_git",
        operation="status"
    )
    
    print("Git 状态:")
    print(status["output"])
    
    # 如果有更改，自动提交
    if "Changes not staged" in status["output"]:
        # 添加所有更改
        add_result = await skills.execute_skill(
            skill_id="git_bot_001_git",
            operation="add",
            files="."
        )
        
        # 提交
        commit_result = await skills.execute_skill(
            skill_id="git_bot_001_git",
            operation="commit",
            message="Auto commit: Update files"
        )
        
        print("✅ 更改已提交")
        
        # 查看日志
        log_result = await skills.execute_skill(
            skill_id="git_bot_001_git",
            operation="log",
            limit=5
        )
        
        print("\n最近提交:")
        print(log_result["output"])

if __name__ == "__main__":
    asyncio.run(git_workflow())
```

---


---

## 主动心跳系统

AIOS v2 支持主动心跳机制，让代理能够定时自动执行检查任务，实现主动行为。这个功能灵感来自 OpenClaw 的 Heartbeat 机制。

### 什么是主动心跳？

主动心跳是一个定时任务系统，代理会按照配置的间隔（如每 30 分钟）自动执行一组检查任务。这让代理从被动响应转变为主动助手。

### 使用场景

- **定时提醒**: 检查日历事件，提前提醒会议或任务
- **系统监控**: 监控资源使用情况，及时发现问题
- **任务跟踪**: 检查待办事项，提醒未完成的任务
- **信息聚合**: 定期汇总新消息、通知或更新
- **健康检查**: 检查系统状态，确保一切正常运行

### 配置心跳

在 `config.yaml` 中配置心跳参数：

```yaml
heartbeat:
  enabled: true           # 是否启用心跳
  interval: 1800          # 心跳间隔（秒），1800 = 30 分钟
  active_hours:           # 活跃时间
    start: "08:00"        # 开始时间
    end: "22:00"          # 结束时间
  checklist_file: "HEARTBEAT.md"  # 检查清单文件名
```

### 创建检查清单

1. 复制示例文件：
```bash
cp workspace/HEARTBEAT.md.example workspace/agent_001/HEARTBEAT.md
```

2. 编辑 `HEARTBEAT.md`，自定义检查项：

```markdown
# 心跳检查清单

请执行以下检查：

- 检查是否有新的重要消息或通知
- 查看日历上的下一个事件或任务
- 监控系统资源使用情况（CPU、内存、磁盘）
- 检查是否有待处理的任务或工作项
- 检查是否有需要提醒的截止日期

## 响应规则

- 如果一切正常：返回 `HEARTBEAT_OK`
- 如果有需要通知的内容：直接返回通知消息
```

### 响应规则

代理执行心跳检查后，会根据情况返回不同的响应：

#### 正常情况（不发送通知）
```
HEARTBEAT_OK
```

或带简短说明（少于 300 字符）：
```
HEARTBEAT_OK - 一切正常，无待处理任务
```

#### 需要通知（发送通知）
```
提醒：您有一个会议将在 30 分钟后开始（下午 3:00）
```

```
警告：系统磁盘使用率已达到 85%，建议清理空间
```

### 工作原理

1. **定时触发**: 代理在活跃时间内按间隔自动触发心跳
2. **读取清单**: 读取 `HEARTBEAT.md` 中的检查项
3. **执行检查**: 调用 LLM 执行检查任务
4. **处理响应**: 
   - 如果返回 `HEARTBEAT_OK`（或带短消息），不发送通知
   - 如果返回其他内容，发送通知给用户

### 最佳实践

#### 1. 保持检查清单简洁

避免过长的检查清单，以节省 token 和响应时间：

```markdown
# ✅ 好的示例
- 检查新消息
- 查看下一个事件
- 监控系统资源

# ❌ 不好的示例
- 检查所有邮件、Slack 消息、Teams 通知、微信消息...
- 详细分析每个日历事件的重要性和优先级...
- 生成完整的系统资源使用报告...
```

#### 2. 合理设置间隔

根据使用场景选择合适的间隔：

- **高频监控**（15-30 分钟）：系统监控、紧急任务
- **常规检查**（30-60 分钟）：日常提醒、任务跟踪
- **低频检查**（1-2 小时）：信息聚合、定期汇总

#### 3. 设置活跃时间

避免在休息时间打扰：

```yaml
active_hours:
  start: "08:00"  # 工作开始
  end: "22:00"    # 睡前
```

#### 4. 明确响应规则

在检查清单中明确说明何时返回 `HEARTBEAT_OK`：

```markdown
## 响应规则

- 如果没有新消息、事件在 1 小时后、资源使用正常：返回 `HEARTBEAT_OK`
- 如果有紧急消息、事件在 30 分钟内、资源使用超过 80%：返回通知消息
```

### 示例场景

#### 场景 1: 会议提醒

**检查清单**:
```markdown
- 查看日历上的下一个事件
- 如果事件在 30 分钟内，提醒用户
```

**响应**:
```
提醒：您有一个会议将在 25 分钟后开始
会议：团队周会
时间：下午 3:00
地点：会议室 A
```

#### 场景 2: 系统监控

**检查清单**:
```markdown
- 检查 CPU 使用率
- 检查内存使用率
- 检查磁盘空间
- 如果任何指标超过 80%，发出警告
```

**响应**:
```
警告：系统资源使用率过高
- CPU: 45%
- 内存: 82% ⚠️
- 磁盘: 88% ⚠️

建议：清理临时文件或关闭不必要的程序
```

#### 场景 3: 任务跟踪

**检查清单**:
```markdown
- 检查待办事项列表
- 如果有今天到期的任务，提醒用户
```

**响应**:
```
任务提醒：您有 2 个任务今天到期
1. 完成项目报告（优先级：高）
2. 回复客户邮件（优先级：中）
```

### 禁用心跳

如果不需要主动心跳，可以在配置中禁用：

```yaml
heartbeat:
  enabled: false
```

或者删除/清空 `HEARTBEAT.md` 文件，心跳会自动跳过。

### 故障排查

#### 心跳没有触发

1. 检查配置是否启用：`heartbeat.enabled: true`
2. 检查是否在活跃时间内
3. 检查 `HEARTBEAT.md` 文件是否存在且有内容
4. 查看日志：`logs/aios.log`

#### 收到太多通知

1. 调整检查清单，提高通知阈值
2. 增加心跳间隔
3. 在响应规则中明确 `HEARTBEAT_OK` 的条件

#### 心跳响应慢

1. 简化检查清单
2. 增加心跳间隔
3. 使用更快的 LLM 模型

---
