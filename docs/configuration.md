# AIOS v2 配置指南

## 目录

1. [配置文件结构](#配置文件结构)
2. [Gateway 配置](#gateway-配置)
3. [代理配置](#代理配置)
4. [LLM 配置](#llm-配置)
5. [记忆配置](#记忆配置)
6. [技能配置](#技能配置)
7. [工具策略配置](#工具策略配置)
8. [监控配置](#监控配置)
9. [环境变量](#环境变量)
10. [高级配置](#高级配置)

---

## 配置文件结构

AIOS v2 使用 YAML 格式的配置文件。默认配置文件为 `config.yaml`。

基本结构：

```yaml
gateway:
  # Gateway 配置
  
agents:
  # 代理配置
  
api:
  # LLM API 配置
  
memory:
  # 记忆系统配置
  
skills:
  # 技能系统配置
  
tool_policy:
  # 工具策略配置
  
heartbeat:
  # 心跳系统配置
  
monitoring:
  # 监控配置
  
persistence:
  # 持久化配置
```

---

## Gateway 配置

Gateway 是 AIOS 的控制平面，负责管理所有代理和会话。

```yaml
gateway:
  host: "0.0.0.0"              # 监听地址
  port: 8765                    # 监听端口
  max_connections: 100          # 最大连接数
  heartbeat_interval: 30        # 心跳间隔（秒）
  message_queue_size: 1000      # 消息队列大小
```

**参数说明**:

- `host`: Gateway 监听的 IP 地址
  - `0.0.0.0`: 监听所有网络接口
  - `127.0.0.1`: 仅本地访问
  
- `port`: WebSocket 服务器端口
  - 默认: 8765
  - 范围: 1024-65535
  
- `max_connections`: 最大并发连接数
  - 默认: 100
  - 建议: 根据服务器资源调整
  
- `heartbeat_interval`: 心跳检测间隔
  - 默认: 30 秒
  - 用于检测连接状态
  
- `message_queue_size`: 消息队列大小
  - 默认: 1000
  - 超过此值会阻塞新消息

---

## 代理配置

配置代理池和代理角色。

```yaml
agents:
  max_agents: 10                # 最大代理数
  default_llm_provider: "openai"  # 默认 LLM 提供商
  default_llm_model: "gpt-4"    # 默认 LLM 模型
  
  roles:
    architect:
      description: "系统架构设计和技术选型"
      default_skills:
        - code_analysis
        - file_system
      llm_provider: "openai"
      llm_model: "gpt-4"
      
    coder:
      description: "代码实现和重构"
      default_skills:
        - code_analysis
        - file_system
        - git
      llm_provider: "anthropic"
      llm_model: "claude-3-5-sonnet-20241022"
      
    researcher:
      description: "信息收集和技术调研"
      default_skills:
        - web_search
        - file_system
      llm_provider: "openai"
      llm_model: "gpt-3.5-turbo"
      
    debugger:
      description: "问题诊断和修复"
      default_skills:
        - code_analysis
        - bash
        - git
      llm_provider: "deepseek"
      llm_model: "deepseek-coder"
      
    tester:
      description: "测试用例设计和执行"
      default_skills:
        - bash
        - file_system
        - code_analysis
      llm_provider: "qwen"
      llm_model: "qwen-turbo"
```

**参数说明**:

- `max_agents`: 代理池最大容量
- `default_llm_provider`: 默认使用的 LLM 提供商
- `default_llm_model`: 默认使用的模型
- `roles`: 代理角色定义
  - `description`: 角色描述
  - `default_skills`: 默认加载的技能
  - `llm_provider`: 该角色使用的 LLM 提供商
  - `llm_model`: 该角色使用的模型

---

## LLM 配置

配置各个 LLM 提供商的 API 密钥和参数。

```yaml
api:
  openai:
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-4"
    base_url: "https://api.openai.com/v1"
    timeout: 60
    max_retries: 3
    
  anthropic:
    api_key: "${ANTHROPIC_API_KEY}"
    model: "claude-3-5-sonnet-20241022"
    timeout: 60
    max_retries: 3
    
  zhipu:
    api_key: "${ZHIPU_API_KEY}"
    model: "glm-4"
    timeout: 60
    
  deepseek:
    api_key: "${DEEPSEEK_API_KEY}"
    model: "deepseek-coder"
    base_url: "https://api.deepseek.com/v1"
    timeout: 60
    
  qwen:
    api_key: "${QWEN_API_KEY}"
    model: "qwen-turbo"
    timeout: 60
```

**支持的提供商**:

### OpenAI

```yaml
openai:
  api_key: "sk-..."
  model: "gpt-4"  # 或 gpt-3.5-turbo, gpt-4-turbo
  base_url: "https://api.openai.com/v1"
  timeout: 60
  max_retries: 3
```

### Anthropic

```yaml
anthropic:
  api_key: "sk-ant-..."
  model: "claude-3-5-sonnet-20241022"
  # 或 claude-3-opus-20240229, claude-3-sonnet-20240229
  timeout: 60
  max_retries: 3
```

### 智谱 AI

```yaml
zhipu:
  api_key: "..."
  model: "glm-4"  # 或 glm-3-turbo
  timeout: 60
```

### DeepSeek

```yaml
deepseek:
  api_key: "sk-..."
  model: "deepseek-coder"  # 或 deepseek-chat
  base_url: "https://api.deepseek.com/v1"
  timeout: 60
```

### 千问

```yaml
qwen:
  api_key: "sk-..."
  model: "qwen-turbo"  # 或 qwen-plus, qwen-max
  timeout: 60
```

---

## 记忆配置

配置短期、长期和情景记忆。

```yaml
memory:
  short_term:
    max_messages: 50            # 最大消息数
    
  long_term:
    enabled: true               # 是否启用
    storage_path: "./data/memory"  # 存储路径
    max_entries: 10000          # 最大条目数
    
  episodic:
    enabled: true
    storage_path: "./data/episodes"
    
  vector:
    enabled: true               # 是否启用向量搜索
    provider: "chromadb"        # 向量数据库提供商
    collection_name: "aios_memory"
    embedding_model: "text-embedding-ada-002"
    
  bm25:
    enabled: true               # 是否启用 BM25 搜索
    k1: 1.5                     # BM25 参数
    b: 0.75                     # BM25 参数
```

**参数说明**:

- `short_term.max_messages`: 短期记忆保留的最大消息数
- `long_term.enabled`: 是否启用长期记忆
- `long_term.storage_path`: 长期记忆存储路径
- `vector.enabled`: 是否启用向量搜索
- `vector.provider`: 向量数据库提供商（chromadb, faiss）
- `bm25.enabled`: 是否启用 BM25 文本搜索

---

## 技能配置

配置技能系统。

```yaml
skills:
  bundled_path: "./bundled_skills"  # 内置技能路径
  custom_path: "./custom_skills"    # 自定义技能路径
  auto_reload: true                 # 自动重载
  watch_interval: 5                 # 监控间隔（秒）
  
  # 技能白名单（可选）
  whitelist:
    - bash
    - file_system
    - web_search
    - code_analysis
    - git
    
  # 技能黑名单（可选）
  blacklist: []
```

**参数说明**:

- `bundled_path`: 内置技能目录
- `custom_path`: 自定义技能目录
- `auto_reload`: 是否自动重载修改的技能
- `watch_interval`: 文件监控间隔
- `whitelist`: 允许加载的技能列表（为空则允许所有）
- `blacklist`: 禁止加载的技能列表

---

## 工具策略配置

配置工具权限和安全策略。

```yaml
tool_policy:
  default_permission: "read"    # 默认权限级别
  
  # 角色权限
  role_permissions:
    architect:
      - read
    coder:
      - read
      - write
    researcher:
      - read
      - network
    debugger:
      - read
      - write
      - execute
    tester:
      - read
      - write
      - execute
      
  # 沙箱配置
  sandbox:
    enabled: true               # 是否启用沙箱
    allowed_paths:              # 允许访问的路径
      - "./workspace"
      - "./data"
    blocked_commands:           # 禁止的命令
      - "rm -rf /"
      - "dd if="
      - "mkfs"
      
  # 操作限制
  limits:
    max_file_size: 10485760     # 最大文件大小（10MB）
    max_execution_time: 300     # 最大执行时间（秒）
    max_network_requests: 100   # 最大网络请求数
```

**权限级别**:

- `read`: 只读权限
- `write`: 读写权限
- `execute`: 执行权限
- `network`: 网络访问权限

---

## 监控配置

配置日志和指标收集。

```yaml
monitoring:
  log_level: "INFO"             # 日志级别
  log_file: "./logs/aios.log"   # 日志文件
  log_rotation: "1 day"         # 日志轮转
  log_retention: "30 days"      # 日志保留
  
  metrics_enabled: true         # 是否启用指标
  metrics_port: 9090            # Prometheus 端口
  
  # 性能监控
  performance:
    enabled: true
    sample_rate: 0.1            # 采样率
    
  # 错误追踪
  error_tracking:
    enabled: true
    max_errors: 1000            # 最大错误数
```

**日志级别**:

- `DEBUG`: 调试信息
- `INFO`: 一般信息
- `WARNING`: 警告信息
- `ERROR`: 错误信息
- `CRITICAL`: 严重错误

---

## 环境变量

可以使用环境变量替代配置文件中的敏感信息。

### 设置环境变量

**Linux/Mac**:

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export ZHIPU_API_KEY="..."
export DEEPSEEK_API_KEY="sk-..."
export QWEN_API_KEY="sk-..."
```

**Windows (PowerShell)**:

```powershell
$env:OPENAI_API_KEY="sk-..."
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

**Windows (CMD)**:

```cmd
set OPENAI_API_KEY=sk-...
set ANTHROPIC_API_KEY=sk-ant-...
```

### 在配置文件中使用

```yaml
api:
  openai:
    api_key: "${OPENAI_API_KEY}"
```

---

## 高级配置

### 持久化配置

```yaml
persistence:
  database:
    type: "sqlite"              # 数据库类型
    path: "./data/aios.db"      # 数据库路径
    
  backup:
    enabled: true               # 是否启用备份
    interval: "1 day"           # 备份间隔
    retention: "30 days"        # 备份保留
    path: "./backups"           # 备份路径
```

### 心跳配置

```yaml
heartbeat:
  enabled: true                 # 是否启用心跳
  interval: 30                  # 心跳间隔（秒）
  timeout: 90                   # 超时时间（秒）
  retry_count: 3                # 重试次数
```

### 任务配置

```yaml
tasks:
  max_concurrent: 10            # 最大并发任务数
  default_priority: "normal"    # 默认优先级
  timeout: 3600                 # 任务超时（秒）
  
  priorities:
    critical: 4
    high: 3
    normal: 2
    low: 1
```

---

## 配置示例

### 开发环境

```yaml
gateway:
  host: "127.0.0.1"
  port: 8765

agents:
  max_agents: 5

api:
  openai:
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-3.5-turbo"

monitoring:
  log_level: "DEBUG"
```

### 生产环境

```yaml
gateway:
  host: "0.0.0.0"
  port: 8765
  max_connections: 1000

agents:
  max_agents: 50

api:
  openai:
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-4"
    max_retries: 5

monitoring:
  log_level: "INFO"
  metrics_enabled: true

persistence:
  backup:
    enabled: true
    interval: "6 hours"
```

---

## 配置验证

验证配置文件：

```bash
aios validate
```

查看当前配置：

```bash
aios info
```

---

**版本**: 2.0.0  
**更新日期**: 2026-02-12
