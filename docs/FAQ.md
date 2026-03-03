# AIOS v2 常见问题

## 目录

1. [安装和配置](#安装和配置)
2. [LLM 提供商](#llm-提供商)
3. [技能系统](#技能系统)
4. [代理管理](#代理管理)
5. [性能优化](#性能优化)
6. [故障排查](#故障排查)
7. [安全和权限](#安全和权限)

---

## 安装和配置

### Q: 支持哪些 Python 版本？

A: AIOS v2 需要 Python 3.11 或更高版本。推荐使用 Python 3.11 或 3.12。

```bash
# 检查 Python 版本
python --version

# 应该显示 3.11.0 或更高
```

### Q: 如何安装可选依赖？

A: 根据需要安装特定的 LLM 提供商：

```bash
# 智谱 AI
pip install "aios-v2[zhipu]"

# 通义千问
pip install "aios-v2[qwen]"

# 安装所有 LLM 提供商
pip install "aios-v2[all-llm]"
```

### Q: 配置文件放在哪里？

A: 默认情况下，AIOS v2 会在以下位置查找配置文件：

1. 当前目录: `./config.yaml`
2. 用户目录: `~/.aios/config.yaml`
3. 系统目录: `/etc/aios/config.yaml`

你也可以使用 `--config` 参数指定配置文件：

```bash
aios start --config /path/to/config.yaml
```

### Q: 如何使用环境变量配置？

A: 所有配置项都可以通过环境变量覆盖：

```bash
# Windows
set OPENAI_API_KEY=sk-your-key
set AIOS_GATEWAY_PORT=8080

# Linux/Mac
export OPENAI_API_KEY=sk-your-key
export AIOS_GATEWAY_PORT=8080
```

环境变量优先级高于配置文件。

### Q: 如何验证配置是否正确？

A: 使用 `aios validate` 命令：

```bash
aios validate

# 详细输出
aios validate --verbose

# 验证特定部分
aios validate --section api
```

---

## LLM 提供商

### Q: 如何切换 LLM 提供商？

A: 有三种方式：

**方法 1: 在配置文件中指定**

```yaml
agents:
  roles:
    coder:
      llm_provider: "anthropic"
      llm_model: "claude-3-5-sonnet-20241022"
```

**方法 2: 在代码中指定**

```python
agent = await agent_pool.create_agent(
    role="coder",
    llm_provider="anthropic"
)
```

**方法 3: 直接创建 LLM 客户端**

```python
from aios.llm import LLMFactory

llm = LLMFactory.create(
    provider="anthropic",
    api_key="sk-ant-your-key"
)
```

### Q: 支持哪些 LLM 提供商？

A: AIOS v2 支持 5 个主流提供商：

1. **OpenAI** - GPT-4, GPT-3.5
2. **Anthropic** - Claude 系列
3. **智谱 AI** - GLM-4
4. **DeepSeek** - DeepSeek-V2
5. **通义千问** - Qwen 系列

### Q: 如何处理 API 密钥？

A: 推荐使用环境变量存储 API 密钥：

```bash
# 设置环境变量
export OPENAI_API_KEY=sk-your-key

# 在配置文件中引用
api:
  openai_api_key: ${OPENAI_API_KEY}
```

不要将 API 密钥直接写在配置文件中并提交到版本控制系统。

### Q: 如何控制 API 调用成本？

A: 几种方法：

**1. 使用便宜的模型**

```yaml
api:
  openai_model: "gpt-3.5-turbo"  # 而不是 gpt-4
```

**2. 设置速率限制**

```yaml
api:
  rate_limit: 100  # 每分钟最多 100 次请求
```

**3. 使用本地缓存**

```yaml
memory:
  long_term:
    enabled: true  # 启用长期记忆，减少重复查询
```

**4. 监控使用情况**

```python
from aios.monitoring import MetricsCollector

metrics = MetricsCollector()
stats = metrics.get_stats()
print(f"总请求数: {stats['total_requests']}")
print(f"总 tokens: {stats['total_tokens']}")
```

### Q: 如何处理 API 超时？

A: 在配置中设置超时：

```yaml
api:
  timeout: 60  # 60 秒超时
  max_retries: 3  # 最多重试 3 次
```

或在代码中：

```python
llm = LLMFactory.create(
    provider="openai",
    timeout=60,
    max_retries=3
)
```

---

## 技能系统

### Q: 如何开发自定义技能？

A: 创建技能文件和文档：

**1. 创建技能目录**

```bash
mkdir -p custom_skills/my_skill
```

**2. 创建技能文件 `my_skill.py`**

```python
"""自定义技能"""

METADATA = {
    "name": "my_skill",
    "version": "1.0.0",
    "description": "我的自定义技能",
    "author": "Your Name"
}

async def skill(operation: str, **kwargs) -> dict:
    """技能主函数"""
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

**3. 创建文档 `SKILL.md`**

```markdown
# My Skill

## 描述
这是一个示例技能。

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

**4. 配置技能路径**

```yaml
skills:
  custom_path: "./custom_skills"
```

### Q: 如何调试技能？

A: 启用调试日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 或在配置中
monitoring:
  log_level: "DEBUG"
```

查看技能执行日志：

```bash
tail -f logs/aios.log | grep skill
```

### Q: 技能执行超时怎么办？

A: 设置技能超时：

```yaml
skills:
  timeout: 30  # 30 秒超时
```

或在执行时指定：

```python
result = await skills.execute_skill(
    skill_id="agent_001_bash",
    command="long_running_command",
    timeout=60  # 60 秒超时
)
```

### Q: 如何热重载技能？

A: 启用热重载：

```yaml
skills:
  hot_reload: true
```

修改技能文件后，系统会自动重新加载。

### Q: 内置技能有哪些？

A: AIOS v2 提供 5 个内置技能：

1. **bash** - 执行 Bash 命令
2. **file_system** - 文件系统操作
3. **web_search** - 网络搜索
4. **code_analysis** - 代码分析
5. **git** - Git 操作

查看详细文档：

```bash
ls bundled_skills/*/SKILL.md
```

---

## 代理管理

### Q: 如何创建多个代理？

A: 使用代理池：

```python
from aios.agents import AgentPool

agent_pool = AgentPool(config)

# 创建多个代理
agent1 = await agent_pool.create_agent(role="architect")
agent2 = await agent_pool.create_agent(role="coder")
agent3 = await agent_pool.create_agent(role="tester")
```

### Q: 如何限制并发代理数？

A: 在配置中设置：

```yaml
agents:
  max_concurrent: 10  # 最多 10 个并发代理
```

### Q: 代理之间如何通信？

A: 使用事件系统：

```python
from aios.core import get_event_loop, EventType

event_loop = get_event_loop()

# 代理 A 发送事件
await event_loop.emit(
    EventType.AGENT_MESSAGE,
    {
        "from": "agent_001",
        "to": "agent_002",
        "content": "请帮我审查这段代码"
    }
)

# 代理 B 接收事件
async def handle_message(event):
    print(f"收到消息: {event.data['content']}")

event_loop.register(EventType.AGENT_MESSAGE, handle_message)
```

### Q: 如何监控代理状态？

A: 使用监控系统：

```python
from aios.monitoring import MetricsCollector

metrics = MetricsCollector()
stats = metrics.get_stats()

print(f"活跃代理: {stats['active_agents']}")
print(f"总请求数: {stats['total_requests']}")
print(f"平均响应时间: {stats['avg_response_time']}ms")
```

或使用 Prometheus：

```yaml
monitoring:
  enable_prometheus: true
  metrics_port: 9090
```

访问 `http://localhost:9090/metrics` 查看指标。

### Q: 如何自定义代理角色？

A: 在配置中添加新角色：

```yaml
agents:
  roles:
    my_custom_role:
      description: "自定义角色描述"
      default_skills:
        - code_analysis
        - file_system
      llm_provider: "openai"
      llm_model: "gpt-4"
      system_prompt: "你是一个专业的..."
```

---

## 性能优化

### Q: 如何提高响应速度？

A: 几种方法：

**1. 使用更快的模型**

```yaml
api:
  openai_model: "gpt-3.5-turbo"  # 比 gpt-4 快
```

**2. 启用记忆缓存**

```yaml
memory:
  long_term:
    enabled: true
```

**3. 减少上下文长度**

```yaml
memory:
  short_term:
    max_messages: 20  # 减少历史消息数
```

**4. 使用流式响应**

```python
async for chunk in llm.stream(messages):
    print(chunk, end='', flush=True)
```

### Q: 如何减少内存使用？

A: 几种方法：

**1. 限制并发代理数**

```yaml
agents:
  max_concurrent: 5
```

**2. 定期清理记忆**

```python
await memory.cleanup(older_than=3600)  # 清理 1 小时前的记忆
```

**3. 限制记忆大小**

```yaml
memory:
  long_term:
    max_entries: 1000
```

### Q: 如何优化数据库性能？

A: 几种方法：

**1. 启用 WAL 模式**

```python
# 在 database.py 中
engine = create_async_engine(
    f"sqlite+aiosqlite:///{db_path}",
    connect_args={"check_same_thread": False},
    echo=False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)
```

**2. 定期备份和清理**

```yaml
persistence:
  backup_enabled: true
  backup_interval: 3600
```

**3. 使用索引**

数据库模型已经包含必要的索引。

---

## 故障排查

### Q: 导入错误怎么办？

A: 检查安装：

```bash
# 运行测试
python test_all_imports.py

# 重新安装
pip install -e . --force-reinstall
```

### Q: API 调用失败怎么办？

A: 检查几个方面：

**1. 验证 API 密钥**

```bash
# 检查环境变量
echo $OPENAI_API_KEY

# 测试 API
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

**2. 检查网络连接**

```bash
ping api.openai.com
```

**3. 查看详细错误**

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

**4. 检查速率限制**

```yaml
api:
  rate_limit: 100
  timeout: 60
```

### Q: 技能执行失败怎么办？

A: 检查几个方面：

**1. 查看错误信息**

```python
result = await skills.execute_skill(...)
if not result["success"]:
    print(f"错误: {result['error']}")
```

**2. 检查权限**

```yaml
tool_policy:
  policies:
    bash:
      permission_level: "elevated"
```

**3. 检查超时设置**

```yaml
skills:
  timeout: 30
```

**4. 查看日志**

```bash
tail -f logs/aios.log | grep ERROR
```

### Q: 系统启动失败怎么办？

A: 检查几个方面：

**1. 验证配置**

```bash
aios validate
```

**2. 检查端口占用**

```bash
# Windows
netstat -ano | findstr :18789

# Linux/Mac
lsof -i :18789
```

**3. 查看启动日志**

```bash
aios start --log-level DEBUG
```

**4. 检查数据目录权限**

```bash
ls -la data/
chmod -R 755 data/
```

### Q: 内存泄漏怎么办？

A: 几种方法：

**1. 定期重启**

```bash
# 使用 cron 定期重启
0 */6 * * * aios stop && aios start
```

**2. 监控内存使用**

```python
import psutil

process = psutil.Process()
print(f"内存使用: {process.memory_info().rss / 1024 / 1024:.2f} MB")
```

**3. 清理资源**

```python
# 定期清理
await memory.cleanup()
await session_mgr.cleanup_expired()
```

---

## 安全和权限

### Q: 如何限制技能权限？

A: 使用工具策略：

```yaml
tool_policy:
  default_permission: "read_only"
  
  policies:
    bash:
      permission_level: "elevated"
      allowed_operations: ["ls", "cat", "grep"]
      denied_operations: ["rm", "curl", "wget"]
      require_confirmation: true
```

### Q: 如何启用沙箱？

A: 在工具策略中启用：

```yaml
tool_policy:
  policies:
    bash:
      sandbox_enabled: true
```

### Q: 如何审计操作？

A: 启用操作日志：

```yaml
monitoring:
  log_level: "INFO"
  log_file: "./logs/aios.log"
```

查看操作日志：

```bash
grep "execute_skill" logs/aios.log
```

### Q: 如何保护 API 密钥？

A: 几种方法：

**1. 使用环境变量**

```bash
export OPENAI_API_KEY=sk-your-key
```

**2. 使用密钥管理服务**

```python
import boto3

# 从 AWS Secrets Manager 获取
client = boto3.client('secretsmanager')
response = client.get_secret_value(SecretId='aios/api_keys')
```

**3. 限制文件权限**

```bash
chmod 600 config.yaml
```

**4. 不要提交到版本控制**

```bash
# .gitignore
config.yaml
.env
```

### Q: 如何防止命令注入？

A: 使用白名单和验证：

```yaml
tool_policy:
  policies:
    bash:
      allowed_operations: ["ls", "cat", "grep"]
      denied_operations: ["rm", "curl", "wget", "sudo"]
```

技能会自动验证和清理输入。

---

## 更多帮助

### 文档

- [用户指南](user-guide.md)
- [开发者指南](developer-guide.md)
- [API 参考](api-reference.md)
- [配置指南](configuration.md)

### 社区

- GitHub Issues: [报告问题]
- 讨论区: [参与讨论]
- 文档: [在线文档]

### 联系我们

- Email: support@aios.ai
- Discord: [加入社区]
- Twitter: @aios_ai

---

**最后更新**: 2026-02-12
**版本**: 2.0.0
