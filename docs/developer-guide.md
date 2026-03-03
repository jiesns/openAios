# AIOS v2 开发者文档

## 目录

1. [架构概览](#架构概览)
2. [核心模块](#核心模块)
3. [开发环境设置](#开发环境设置)
4. [扩展开发](#扩展开发)
5. [测试指南](#测试指南)
6. [最佳实践](#最佳实践)

---

## 架构概览

### 系统架构

```
┌─────────────────────────────────────────┐
│           Gateway (控制平面)              │
│  ┌─────────────────────────────────┐   │
│  │      Event Loop (事件循环)       │   │
│  └─────────────────────────────────┘   │
│  ┌─────────────────────────────────┐   │
│  │   Session Manager (会话管理)     │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
         │              │              │
    ┌────┴────┐    ┌────┴────┐   ┌────┴────┐
    │ Agent 1 │    │ Agent 2 │   │ Agent N │
    └─────────┘    └─────────┘   └─────────┘
         │              │              │
    ┌────┴──────────────┴──────────────┴────┐
    │         共享服务层                      │
    │  ┌──────────┐  ┌──────────┐          │
    │  │  Memory  │  │  Skills  │          │
    │  └──────────┘  └──────────┘          │
    │  ┌──────────┐  ┌──────────┐          │
    │  │   LLM    │  │   Tools  │          │
    │  └──────────┘  └──────────┘          │
    └─────────────────────────────────────┘
```

### 设计原则

1. **事件驱动**: 所有操作通过事件触发
2. **异步优先**: 使用 async/await 提高并发性能
3. **依赖注入**: 模块间松耦合
4. **单一职责**: 每个模块专注一个功能
5. **可扩展性**: 插件化架构

---

## 核心模块

### 1. Gateway 模块

**职责**: 统一的控制平面，管理所有代理和会话

**核心类**:

```python
class Gateway:
    """Gateway 控制平面"""
    
    async def start(self):
        """启动 Gateway"""
        
    async def stop(self):
        """停止 Gateway"""
        
    async def route_message(self, message: dict):
        """路由消息到对应的代理"""
```

**关键文件**:
- `src/aios/gateway/gateway.py` - Gateway 主类
- `src/aios/gateway/router.py` - 消息路由器
- `src/aios/gateway/websocket.py` - WebSocket 服务器

### 2. 事件循环模块

**职责**: 异步事件处理和任务调度

**核心类**:

```python
class EventLoop:
    """事件驱动循环"""
    
    async def emit(self, event: str, data: dict):
        """发出事件"""
        
    def on(self, event: str, handler: Callable):
        """注册事件处理器"""
```

**关键文件**:
- `src/aios/core/event_loop.py`

### 3. 代理模块

**职责**: 代理生命周期管理和执行

**核心类**:

```python
class AgentPool:
    """代理池管理"""
    
    async def create_agent(self, role: str) -> str:
        """创建新代理"""
        
    async def destroy_agent(self, agent_id: str):
        """销毁代理"""

class AgentLoop:
    """代理执行循环"""
    
    async def run(self):
        """运行代理循环"""
```

**关键文件**:
- `src/aios/agents/agent_pool.py`
- `src/aios/agents/agent_loop.py`

### 4. LLM 模块

**职责**: 统一的 LLM 接口和多提供商支持

**核心类**:

```python
class LLMFactory:
    """LLM 工厂"""
    
    @staticmethod
    def create(provider: str, **kwargs) -> BaseLLM:
        """创建 LLM 客户端"""

class BaseLLM:
    """LLM 基类"""
    
    async def chat(self, messages: list) -> str:
        """聊天接口"""
        
    async def stream_chat(self, messages: list):
        """流式聊天"""
```

**支持的提供商**:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude 3.5, Claude 3)
- 智谱 AI (GLM-4, GLM-3)
- DeepSeek (DeepSeek-V2, DeepSeek-Coder)
- 千问 (Qwen-Turbo, Qwen-Plus, Qwen-Max)

**关键文件**:
- `src/aios/llm/base.py` - 基类
- `src/aios/llm/factory.py` - 工厂
- `src/aios/llm/*_client.py` - 各提供商实现

### 5. 记忆模块

**职责**: 短期、长期、情景记忆管理

**核心类**:

```python
class MemorySystem:
    """记忆系统"""
    
    async def add_short_term(self, role: str, content: str):
        """添加短期记忆"""
        
    async def add_long_term(self, content: str, metadata: dict):
        """添加长期记忆"""
        
    async def search(self, query: str, memory_type: str):
        """搜索记忆"""
```

**关键文件**:
- `src/aios/memory/memory_system.py`
- `src/aios/memory/bm25_index.py`

### 6. 技能模块

**职责**: 动态加载和执行技能

**核心类**:

```python
class SkillSystem:
    """技能系统"""
    
    async def load_skill(self, skill_path: str):
        """加载技能"""
        
    async def execute_skill(self, skill_id: str, **kwargs):
        """执行技能"""
        
    async def reload_skill(self, skill_id: str):
        """热重载技能"""
```

**关键文件**:
- `src/aios/skills/skill_system.py`

---

## 开发环境设置

### 1. 克隆项目

```bash
git clone https://github.com/your-org/aios-v2.git
cd aios-v2
```

### 2. 安装开发依赖

```bash
poetry install --with dev
```

### 3. 配置开发环境

```bash
# 复制配置
cp config.example.yaml config.dev.yaml

# 设置环境变量
export AIOS_CONFIG=config.dev.yaml
export AIOS_ENV=development
```

### 4. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/unit/test_gateway.py

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

### 5. 代码质量检查

```bash
# 格式化代码
black src tests

# 检查代码风格
ruff check src tests

# 类型检查
mypy src
```

---

## 扩展开发

### 开发自定义技能

#### 1. 创建技能目录

```bash
mkdir -p custom_skills/my_skill
```

#### 2. 实现技能

创建 `custom_skills/my_skill/my_skill.py`:

```python
"""自定义技能"""
import logging
from typing import Any

logger = logging.getLogger(__name__)

METADATA = {
    "name": "my_skill",
    "version": "1.0.0",
    "description": "我的自定义技能",
    "author": "Your Name",
    "operations": ["operation1", "operation2"]
}

async def skill(operation: str, **kwargs) -> dict[str, Any]:
    """
    技能主函数
    
    Args:
        operation: 操作类型
        **kwargs: 操作参数
        
    Returns:
        执行结果字典
    """
    try:
        if operation == "operation1":
            return await _operation1(**kwargs)
        elif operation == "operation2":
            return await _operation2(**kwargs)
        else:
            return {
                "success": False,
                "error": f"未知操作: {operation}"
            }
    except Exception as e:
        logger.error(f"技能执行失败: {e}")
        return {
            "success": False,
            "error": str(e)
        }

async def _operation1(**kwargs) -> dict:
    """操作 1 实现"""
    # 实现逻辑
    return {"success": True, "result": "..."}

async def _operation2(**kwargs) -> dict:
    """操作 2 实现"""
    # 实现逻辑
    return {"success": True, "result": "..."}
```

#### 3. 编写文档

创建 `custom_skills/my_skill/SKILL.md`:

```markdown
# My Skill

## 描述
技能功能描述

## 功能列表
- operation1: 操作 1 说明
- operation2: 操作 2 说明

## 参数说明
### operation1
- param1 (str): 参数 1 说明
- param2 (int, optional): 参数 2 说明

## 使用示例
\`\`\`python
result = await skills.execute_skill(
    skill_id="agent_001_my_skill",
    operation="operation1",
    param1="value"
)
\`\`\`
```

#### 4. 测试技能

```python
import pytest
from aios.skills import SkillSystem

@pytest.mark.asyncio
async def test_my_skill():
    skills = SkillSystem(
        agent_id="test_agent",
        custom_path="./custom_skills"
    )
    await skills.initialize()
    
    result = await skills.execute_skill(
        skill_id="test_agent_my_skill",
        operation="operation1",
        param1="test"
    )
    
    assert result["success"] is True
```

### 开发自定义 LLM 提供商

#### 1. 创建客户端类

创建 `src/aios/llm/custom_client.py`:

```python
"""自定义 LLM 客户端"""
from typing import AsyncIterator
from .base import BaseLLM

class CustomLLM(BaseLLM):
    """自定义 LLM 客户端"""
    
    def __init__(self, api_key: str, model: str, **kwargs):
        super().__init__(api_key, model, **kwargs)
        # 初始化客户端
        
    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """聊天接口"""
        # 实现聊天逻辑
        pass
        
    async def stream_chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> AsyncIterator[str]:
        """流式聊天"""
        # 实现流式聊天逻辑
        pass
```

#### 2. 注册到工厂

修改 `src/aios/llm/factory.py`:

```python
from .custom_client import CustomLLM

class LLMFactory:
    _providers = {
        # ... 现有提供商
        "custom": CustomLLM,
    }
```

#### 3. 添加配置支持

在 `config.yaml` 中添加:

```yaml
api:
  custom:
    api_key: "your-api-key"
    model: "custom-model"
    base_url: "https://api.custom.com"
```

---

## 测试指南

### 单元测试

```python
import pytest
from aios.core import Config

@pytest.fixture
def config():
    """测试配置"""
    return Config.from_file("config.test.yaml")

@pytest.mark.asyncio
async def test_gateway_start(config):
    """测试 Gateway 启动"""
    from aios.gateway import Gateway
    
    gateway = Gateway(config)
    await gateway.start()
    
    assert gateway.is_running
    
    await gateway.stop()
```

### 集成测试

```python
@pytest.mark.asyncio
async def test_agent_workflow(config):
    """测试代理工作流"""
    from aios.gateway import Gateway
    from aios.agents import AgentPool
    
    gateway = Gateway(config)
    await gateway.start()
    
    agent_pool = AgentPool(config)
    agent_id = await agent_pool.create_agent("coder")
    
    # 发送消息
    response = await gateway.route_message({
        "agent_id": agent_id,
        "content": "Hello"
    })
    
    assert response is not None
    
    await gateway.stop()
```

### 性能测试

```python
import time

@pytest.mark.asyncio
async def test_concurrent_agents(config):
    """测试并发代理性能"""
    agent_pool = AgentPool(config)
    
    start = time.time()
    
    # 创建 100 个代理
    agents = []
    for i in range(100):
        agent_id = await agent_pool.create_agent("coder")
        agents.append(agent_id)
    
    elapsed = time.time() - start
    
    assert elapsed < 5.0  # 应在 5 秒内完成
    assert len(agents) == 100
```

---

## 最佳实践

### 1. 异步编程

```python
# ✅ 好的做法
async def process_messages(messages: list):
    tasks = [process_message(msg) for msg in messages]
    results = await asyncio.gather(*tasks)
    return results

# ❌ 不好的做法
async def process_messages(messages: list):
    results = []
    for msg in messages:
        result = await process_message(msg)  # 串行执行
        results.append(result)
    return results
```

### 2. 错误处理

```python
# ✅ 好的做法
async def execute_skill(skill_id: str, **kwargs):
    try:
        result = await self._execute(skill_id, **kwargs)
        return result
    except SkillNotFoundError as e:
        logger.error(f"技能未找到: {skill_id}")
        raise
    except Exception as e:
        logger.error(f"技能执行失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}

# ❌ 不好的做法
async def execute_skill(skill_id: str, **kwargs):
    result = await self._execute(skill_id, **kwargs)
    return result  # 没有错误处理
```

### 3. 资源管理

```python
# ✅ 好的做法
class Gateway:
    async def __aenter__(self):
        await self.start()
        return self
        
    async def __aexit__(self, *args):
        await self.stop()

# 使用
async with Gateway(config) as gateway:
    await gateway.route_message(msg)

# ❌ 不好的做法
gateway = Gateway(config)
await gateway.start()
# ... 可能忘记调用 stop()
```

### 4. 配置管理

```python
# ✅ 好的做法
from dataclasses import dataclass

@dataclass
class SkillConfig:
    bundled_path: str
    custom_path: str
    auto_reload: bool = True
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(**data)

# ❌ 不好的做法
skill_config = {
    "bundled_path": "...",
    "custom_path": "...",
    # 使用字典，没有类型检查
}
```

### 5. 日志记录

```python
# ✅ 好的做法
logger.info(f"创建代理: {agent_id}, 角色: {role}")
logger.debug(f"代理配置: {config}")
logger.error(f"代理创建失败: {e}", exc_info=True)

# ❌ 不好的做法
print(f"创建代理: {agent_id}")  # 使用 print
logger.info(f"错误: {e}")  # 错误级别不对
```

---

## 贡献指南

### 提交代码

1. Fork 项目
2. 创建特性分支: `git checkout -b feature/my-feature`
3. 提交更改: `git commit -am 'Add my feature'`
4. 推送分支: `git push origin feature/my-feature`
5. 创建 Pull Request

### 代码规范

- 使用 Black 格式化代码
- 使用 Ruff 检查代码风格
- 使用 mypy 进行类型检查
- 编写单元测试
- 更新文档

### Commit 消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

类型:
- feat: 新功能
- fix: 修复
- docs: 文档
- style: 格式
- refactor: 重构
- test: 测试
- chore: 构建

示例:
```
feat(skills): 添加代码分析技能

- 实现语法检查
- 实现复杂度分析
- 添加单元测试

Closes #123
```

---

**版本**: 2.0.0  
**更新日期**: 2026-02-12
