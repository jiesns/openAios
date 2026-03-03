# 知识图谱系统快速开始指南

## 目录
1. [安装](#安装)
2. [基本使用](#基本使用)
3. [REST API](#rest-api)
4. [Python SDK](#python-sdk)
5. [AIOS 集成](#aios-集成)
6. [示例代码](#示例代码)

## 安装

### 1. 安装依赖

```bash
# 安装 Python 依赖
pip install spacy networkx fastapi uvicorn requests aiohttp

# 下载 spaCy 英文模型
python -m spacy download en_core_web_sm
```

### 2. 验证安装

```bash
# 运行测试
python -m pytest aios-v2/src/aios/knowledge_graph/tests/ -v
```

## 基本使用

### 直接使用 KnowledgeGraphManager

```python
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import EntityType, RelationType

# 创建管理器
manager = KnowledgeGraphManager(
    persist_path="data/kg.db",
    auto_save=True,
    enable_extraction=True
)

# 从文本提取知识
text = "Alice works at Google and uses Python for development."
entities, relations = manager.extract_from_text(text)

print(f"提取到 {len(entities)} 个实体和 {len(relations)} 个关系")

# 查询图谱
stats = manager.get_stats()
print(f"图谱包含 {stats['entity_count']} 个实体")

# 获取特定类型的实体
persons = manager.get_entities_by_type(EntityType.PERSON)
for person in persons:
    print(f"人物: {person.name}")
```

## REST API

### 1. 启动 API 服务器

```bash
# 方式 1: 使用 Python 模块
python -m aios.knowledge_graph.api.server

# 方式 2: 使用 uvicorn
uvicorn aios.knowledge_graph.api.app:app --reload

# 方式 3: 指定端口
python -m aios.knowledge_graph.api.server --port 8080
```

服务器启动后，访问：
- API 文档: http://localhost:8000/docs
- 备用文档: http://localhost:8000/redoc

### 2. 使用 API

#### 使用 curl

```bash
# 创建实体
curl -X POST http://localhost:8000/entities \
  -H "Content-Type: application/json" \
  -d '{
    "type": "Person",
    "name": "Alice",
    "confidence": 0.9
  }'

# 获取统计信息
curl http://localhost:8000/stats

# 列出实体
curl "http://localhost:8000/entities?entity_type=Person&limit=10"
```

#### 使用 Python requests

```python
import requests

BASE_URL = "http://localhost:8000"

# 创建实体
response = requests.post(
    f"{BASE_URL}/entities",
    json={
        "type": "Person",
        "name": "Alice",
        "confidence": 0.9
    }
)
entity = response.json()
print(f"创建实体: {entity['id']}")

# 获取统计
stats = requests.get(f"{BASE_URL}/stats").json()
print(f"实体数: {stats['entity_count']}")
```

### 3. API 认证（可选）

```bash
# 设置 API 密钥
export KG_API_KEY="your-secret-key"

# 使用 API 密钥
curl -H "X-API-Key: your-secret-key" http://localhost:8000/entities
```

## Python SDK

### 1. 同步客户端

```python
from aios.knowledge_graph.sdk import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType

# 创建客户端
with KnowledgeGraphClient(base_url="http://localhost:8000") as client:
    
    # 创建实体
    person = client.create_entity(
        entity_type=EntityType.PERSON,
        name="Alice",
        attributes={"role": "developer"},
        confidence=0.9
    )
    
    # 创建关系
    project = client.create_entity(
        entity_type=EntityType.PROJECT,
        name="AIOS",
        confidence=0.95
    )
    
    relation = client.create_relation(
        subject_id=person["id"],
        relation_type=RelationType.WORKS_ON,
        object_id=project["id"],
        confidence=0.85
    )
    
    # 查询
    neighbors = client.get_neighbors(person["id"])
    stats = client.get_stats()
    
    print(f"邻居数: {len(neighbors)}")
    print(f"总实体数: {stats['entity_count']}")
```

### 2. 异步客户端

```python
import asyncio
from aios.knowledge_graph.sdk import AsyncKnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType

async def main():
    async with AsyncKnowledgeGraphClient() as client:
        # 创建实体
        entity = await client.create_entity(
            entity_type=EntityType.PERSON,
            name="Bob",
            confidence=0.9
        )
        
        # 获取统计
        stats = await client.get_stats()
        print(stats)

asyncio.run(main())
```

## AIOS 集成

### 1. 基本集成

```python
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

# 创建适配器
adapter = AIOSKnowledgeGraphAdapter(
    auto_extract=True,
    enable_recommendations=True
)

# 初始化
adapter.initialize_on_startup()

# 在 AIOS 关闭时保存
adapter.shutdown()
```

### 2. 会话消息追踪

```python
# 追踪用户对话
adapter.on_session_message(
    session_id="session_123",
    user_message="I'm working on the AIOS project",
    assistant_response="Great! AIOS is an AI operating system."
)
```

### 3. 技能使用追踪

```python
# 追踪技能使用
adapter.on_skill_used(
    skill_name="Code Generator",
    skill_description="Generates code based on requirements",
    user_id="user_123",
    success=True
)
```

### 4. 任务完成追踪

```python
# 追踪任务完成
adapter.on_task_completed(
    task_name="Implement REST API",
    task_description="Create FastAPI endpoints",
    project_name="Knowledge Graph System",
    user_id="user_123"
)
```

### 5. 上下文增强

```python
# 获取查询的相关上下文
context = adapter.get_context_for_query(
    query="How do I use the knowledge graph API?",
    max_entities=10
)

# 使用上下文增强 LLM 提示
enhanced_prompt = f"""
Context from knowledge graph:
{context}

User query: {query}
"""
```

### 6. 智能推荐

```python
# 推荐技能
skills = adapter.recommend_skills(
    user_id="user_123",
    top_k=5
)

for skill in skills:
    print(f"推荐技能: {skill['name']}")

# 推荐相关实体
related = adapter.recommend_related_entities(
    entity_id="project_aios",
    top_k=5
)
```

## 示例代码

### 运行示例

```bash
# 确保 API 服务器正在运行
python -m aios.knowledge_graph.api.server

# 在另一个终端运行示例
cd aios-v2/src/aios/knowledge_graph

# REST API 示例
python examples/api_example.py

# Python SDK 示例
python examples/sdk_example.py

# AIOS 集成示例
python examples/aios_integration_example.py

# 基本使用示例
python examples/basic_usage.py
```

### 示例文件

- `examples/basic_usage.py` - 基本使用示例
- `examples/api_example.py` - REST API 使用示例
- `examples/sdk_example.py` - Python SDK 使用示例
- `examples/aios_integration_example.py` - AIOS 集成示例

## 常见问题

### 1. spaCy 模型未安装

```bash
# 错误: Can't find model 'en_core_web_sm'
# 解决: 下载模型
python -m spacy download en_core_web_sm
```

### 2. API 服务器连接失败

```bash
# 错误: Connection refused
# 解决: 启动 API 服务器
python -m aios.knowledge_graph.api.server
```

### 3. 持久化存储问题

```python
# 确保存储目录存在
import os
os.makedirs("data", exist_ok=True)

# 创建管理器时指定路径
manager = KnowledgeGraphManager(persist_path="data/kg.db")
```

### 4. 内存使用过高

```python
# 限制图谱大小
stats = manager.get_stats()
if stats["entity_count"] > 10000:
    # 实现清理策略
    manager.clear()
```

## 下一步

- 阅读完整文档: `README.md`
- 查看 API 参考: `api/README.md`
- 查看 SDK 文档: `sdk/README.md`
- 查看集成文档: `integration/README.md`
- 运行测试: `pytest tests/ -v`

## 获取帮助

- 查看文档: `aios-v2/src/aios/knowledge_graph/README.md`
- 查看示例: `aios-v2/src/aios/knowledge_graph/examples/`
- 查看测试: `aios-v2/src/aios/knowledge_graph/tests/`

---

**版本**: 1.0  
**更新日期**: 2026-02-28
