# 贡献指南

感谢你对 AIOS v2 项目的关注！我们欢迎所有形式的贡献。

## 目录

1. [行为准则](#行为准则)
2. [如何贡献](#如何贡献)
3. [开发流程](#开发流程)
4. [代码规范](#代码规范)
5. [提交规范](#提交规范)
6. [测试要求](#测试要求)
7. [文档要求](#文档要求)

---

## 行为准则

### 我们的承诺

为了营造一个开放和友好的环境，我们承诺：

- 尊重不同的观点和经验
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 人身攻击或侮辱性评论
- 公开或私下的骚扰
- 未经许可发布他人的私人信息
- 其他不道德或不专业的行为

---

## 如何贡献

### 报告 Bug

如果你发现了 bug，请创建一个 Issue，包含：

1. **清晰的标题**: 简短描述问题
2. **重现步骤**: 详细的重现步骤
3. **预期行为**: 你期望发生什么
4. **实际行为**: 实际发生了什么
5. **环境信息**: 操作系统、Python 版本等
6. **日志信息**: 相关的错误日志

**示例**:

```markdown
## Bug 描述
代理创建失败，返回 500 错误

## 重现步骤
1. 启动 AIOS: `aios start`
2. 创建代理: `agent_pool.create_agent("coder")`
3. 观察错误

## 预期行为
成功创建代理并返回 agent_id

## 实际行为
抛出异常: `ValueError: Invalid role`

## 环境
- OS: Ubuntu 22.04
- Python: 3.11.5
- AIOS: 2.0.0

## 日志
```
ERROR: Failed to create agent: Invalid role
```
```

### 提出新功能

如果你有新功能的想法，请创建一个 Issue，包含：

1. **功能描述**: 清晰描述新功能
2. **使用场景**: 为什么需要这个功能
3. **实现建议**: 如何实现（可选）
4. **替代方案**: 其他可能的解决方案

### 提交代码

1. Fork 项目
2. 创建特性分支
3. 编写代码和测试
4. 提交 Pull Request

---

## 开发流程

### 1. 设置开发环境

```bash
# Fork 并克隆项目
git clone https://github.com/your-username/aios-v2.git
cd aios-v2

# 安装 Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 安装依赖
poetry install --with dev

# 激活虚拟环境
poetry shell
```

### 2. 创建分支

```bash
# 从 main 分支创建新分支
git checkout -b feature/my-feature

# 或修复 bug
git checkout -b fix/my-bugfix
```

分支命名规范：
- `feature/` - 新功能
- `fix/` - Bug 修复
- `docs/` - 文档更新
- `refactor/` - 代码重构
- `test/` - 测试相关

### 3. 编写代码

遵循 [代码规范](#代码规范) 编写代码。

### 4. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/unit/test_gateway.py

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

### 5. 代码检查

```bash
# 格式化代码
black src tests

# 检查代码风格
ruff check src tests

# 类型检查
mypy src

# 或使用 pre-commit
pre-commit run --all-files
```

### 6. 提交更改

```bash
git add .
git commit -m "feat(skills): 添加代码分析技能"
```

遵循 [提交规范](#提交规范)。

### 7. 推送分支

```bash
git push origin feature/my-feature
```

### 8. 创建 Pull Request

在 GitHub 上创建 Pull Request，包含：

1. **清晰的标题**: 描述更改内容
2. **详细的描述**: 说明为什么需要这个更改
3. **相关 Issue**: 链接相关的 Issue
4. **测试说明**: 如何测试这个更改
5. **截图**: 如果有 UI 更改，提供截图

**PR 模板**:

```markdown
## 更改描述
简要描述这个 PR 的内容

## 相关 Issue
Closes #123

## 更改类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 文档更新
- [ ] 代码重构
- [ ] 性能优化

## 测试
- [ ] 添加了单元测试
- [ ] 所有测试通过
- [ ] 手动测试通过

## 检查清单
- [ ] 代码遵循项目规范
- [ ] 更新了相关文档
- [ ] 添加了必要的注释
- [ ] 没有引入新的警告
```

---

## 代码规范

### Python 代码风格

遵循 PEP 8 和项目特定规范：

#### 1. 格式化

使用 Black 格式化代码：

```bash
black src tests
```

配置（`pyproject.toml`）：

```toml
[tool.black]
line-length = 100
target-version = ['py311']
```

#### 2. 导入顺序

```python
# 标准库
import os
import sys
from typing import Optional

# 第三方库
import yaml
from sqlalchemy import create_engine

# 本地模块
from aios.core import Config
from aios.llm import LLMFactory
```

#### 3. 类型提示

所有函数都应该有类型提示：

```python
def create_agent(
    role: str,
    llm_provider: str = "openai",
    llm_model: str = "gpt-4"
) -> str:
    """创建代理"""
    pass
```

#### 4. 文档字符串

使用中文编写详细的 docstrings：

```python
async def execute_skill(
    self,
    skill_id: str,
    **kwargs
) -> dict[str, Any]:
    """
    执行技能
    
    Args:
        skill_id: 技能 ID，格式为 "agent_id_skill_name"
        **kwargs: 技能参数
        
    Returns:
        执行结果字典，包含 success 和 result/error 字段
        
    Raises:
        SkillNotFoundError: 技能不存在
        SkillExecutionError: 技能执行失败
        
    Example:
        >>> result = await skills.execute_skill(
        ...     skill_id="agent_001_bash",
        ...     command="ls -la"
        ... )
        >>> print(result["success"])
        True
    """
    pass
```

#### 5. 错误处理

```python
# ✅ 好的做法
try:
    result = await self._execute(skill_id, **kwargs)
    return result
except SkillNotFoundError:
    logger.error(f"技能未找到: {skill_id}")
    raise
except Exception as e:
    logger.error(f"技能执行失败: {e}", exc_info=True)
    return {"success": False, "error": str(e)}

# ❌ 不好的做法
try:
    result = await self._execute(skill_id, **kwargs)
    return result
except:  # 不要使用裸 except
    pass  # 不要忽略错误
```

#### 6. 异步编程

```python
# ✅ 好的做法 - 并发执行
async def process_messages(messages: list):
    tasks = [process_message(msg) for msg in messages]
    results = await asyncio.gather(*tasks)
    return results

# ❌ 不好的做法 - 串行执行
async def process_messages(messages: list):
    results = []
    for msg in messages:
        result = await process_message(msg)
        results.append(result)
    return results
```

### 代码质量工具

#### Ruff

```bash
ruff check src tests
```

配置（`pyproject.toml`）：

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
ignore = ["E501"]
```

#### Mypy

```bash
mypy src
```

配置（`pyproject.toml`）：

```toml
[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

---

## 提交规范

使用 Conventional Commits 规范：

### 格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type

- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 代码重构
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建/工具相关

### Scope

模块名称：
- `core`: 核心模块
- `gateway`: Gateway 模块
- `agents`: 代理模块
- `llm`: LLM 模块
- `memory`: 记忆模块
- `skills`: 技能模块
- `tools`: 工具模块
- `monitoring`: 监控模块

### 示例

```
feat(skills): 添加代码分析技能

- 实现语法检查功能
- 实现复杂度分析功能
- 添加单元测试

Closes #123
```

```
fix(gateway): 修复消息路由错误

修复了当代理不存在时路由失败的问题

Fixes #456
```

---

## 测试要求

### 单元测试

所有新功能都应该有单元测试：

```python
import pytest
from aios.skills import SkillSystem

@pytest.mark.asyncio
async def test_execute_skill():
    """测试技能执行"""
    skills = SkillSystem(
        agent_id="test_agent",
        bundled_path="./bundled_skills"
    )
    await skills.initialize()
    
    result = await skills.execute_skill(
        skill_id="test_agent_bash",
        command="echo 'test'"
    )
    
    assert result["success"] is True
    assert "test" in result["output"]
```

### 测试覆盖率

- 新代码应该有至少 80% 的测试覆盖率
- 关键模块应该有 90%+ 的覆盖率

```bash
pytest --cov=src --cov-report=term-missing
```

### 集成测试

对于涉及多个模块的功能，编写集成测试：

```python
@pytest.mark.asyncio
async def test_agent_workflow():
    """测试完整的代理工作流"""
    # 启动 Gateway
    gateway = Gateway(config)
    await gateway.start()
    
    # 创建代理
    agent_pool = AgentPool(config)
    agent_id = await agent_pool.create_agent("coder")
    
    # 发送消息
    response = await gateway.route_message({
        "agent_id": agent_id,
        "content": "Hello"
    })
    
    assert response is not None
    
    # 清理
    await gateway.stop()
```

---

## 文档要求

### 代码文档

- 所有公共 API 都应该有详细的 docstrings
- 使用中文编写文档
- 包含参数说明、返回值、异常和示例

### 用户文档

如果添加了新功能，更新相关文档：

- `docs/user-guide.md` - 用户指南
- `docs/developer-guide.md` - 开发者文档
- `docs/api-reference.md` - API 参考
- `docs/configuration.md` - 配置指南

### README

如果有重大更改，更新 README.md。

---

## 发布流程

（仅限维护者）

1. 更新版本号
2. 更新 CHANGELOG
3. 创建 Git tag
4. 发布到 PyPI

---

## 获取帮助

如果你有任何问题：

1. 查看 [文档](docs/)
2. 搜索 [Issues](https://github.com/your-org/aios-v2/issues)
3. 创建新 Issue
4. 加入讨论组

---

## 许可证

通过贡献代码，你同意你的贡献将在 MIT 许可证下发布。

---

**感谢你的贡献！** 🎉

