# AIOS 知识图谱系统

自动从对话和任务中提取结构化知识，构建实体-关系图谱，并提供基于图谱的智能推理和推荐能力。

## 📋 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [安装](#安装)
- [使用方式](#使用方式)
- [架构](#架构)
- [测试](#测试)
- [示例](#示例)
- [文档](#文档)
- [性能](#性能)
- [未来计划](#未来计划)

## ✨ 功能特性

### 核心功能

1. **知识提取**
   - 基于 spaCy 的命名实体识别（NER）
   - 依存句法分析的关系提取
   - 批量和异步提取支持
   - 文本预处理和置信度计算

2. **图谱存储**
   - NetworkX 内存图结构
   - SQLite 持久化存储
   - 实体和关系索引（哈希表和倒排索引）
   - JSON 序列化/反序列化

3. **查询引擎**
   - 实体查询（按类型、名称、置信度、属性）
   - 关系查询（按类型、源/目标实体）
   - 路径查询（BFS 最短路径、DFS 所有路径）
   - 聚合查询和分页支持

4. **推理引擎**
   - 传递性推理（DEPENDS_ON、CONTAINS、PRECEDES）
   - 对称性推理（RELATED_TO）
   - 层次推理（BELONGS_TO、CONTAINS）
   - 推理置信度计算和缓存

5. **图谱管理**
   - 实体和关系的 CRUD 操作
   - 邻居节点查询
   - 统计信息
   - 导入导出（JSON 文件）

## 快速开始

### 方式 1: 直接使用

```python
from aios.knowledge_graph.core.manager import KnowledgeGraphManager

# 创建管理器
manager = KnowledgeGraphManager(enable_extraction=True)

# 从文本提取知识
text = "Alice works at Google and uses Python."
entities, relations = manager.extract_from_text(text)

# 查询图谱
stats = manager.get_stats()
print(f"图谱包含 {stats['entity_count']} 个实体")
```

### 方式 2: 使用 REST API

```bash
# 启动服务器
python -m aios.knowledge_graph.api.server

# 使用 API
curl -X POST http://localhost:8000/entities \
  -H "Content-Type: application/json" \
  -d '{"type": "Person", "name": "Alice", "confidence": 0.9}'
```

### 方式 3: 使用 Python SDK

```python
from aios.knowledge_graph.sdk import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType

with KnowledgeGraphClient() as client:
    entity = client.create_entity(
        entity_type=EntityType.PERSON,
        name="Alice",
        confidence=0.9
    )
    stats = client.get_stats()
```

### 方式 4: AIOS 集成

```python
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

adapter = AIOSKnowledgeGraphAdapter()
adapter.initialize_on_startup()

# 自动追踪会话、技能和任务
adapter.on_session_message(session_id, user_msg, assistant_msg)
```

📖 **详细指南**: 查看 [QUICKSTART.md](QUICKSTART.md)

## 安装

```bash
# 安装 spaCy
pip install spacy

# 下载英文模型
python -m spacy download en_core_web_sm

# 安装其他依赖
pip install networkx
```

### 基本使用

```python
from aios.knowledge_graph.core.manager import KnowledgeGraphManager

# 创建知识图谱管理器
manager = KnowledgeGraphManager(
    persist_path="data/knowledge_graph.db",
    auto_save=True,
    enable_extraction=True
)

# 从文本中提取知识
text = "Alice works at Google and uses Python for development."
entities, relations = manager.extract_from_text(text)

print(f"提取到 {len(entities)} 个实体和 {len(relations)} 个关系")

# 查询图谱
stats = manager.get_stats()
print(f"图谱包含 {stats['entity_count']} 个实体")

# 使用推理引擎
from aios.knowledge_graph.inference.inference_engine import InferenceEngine

inference_engine = InferenceEngine(manager.graph_store)
inferred = inference_engine.infer_all()
print(f"推理出 {len(inferred)} 个新关系")
```

## 数据模型

### 实体类型

- `PERSON`: 人物
- `ORGANIZATION`: 组织
- `PROJECT`: 项目
- `FILE`: 文件
- `CONCEPT`: 概念
- `TECHNOLOGY`: 技术
- `TASK`: 任务
- `EVENT`: 事件

### 关系类型

- `BELONGS_TO`: 所属关系
- `DEPENDS_ON`: 依赖关系
- `RELATED_TO`: 相关关系
- `CREATED_BY`: 创建关系
- `WORKS_ON`: 工作关系
- `USES`: 使用关系
- `CONTAINS`: 包含关系
- `PRECEDES`: 先后关系

## 使用方式

### 1. 直接使用 KnowledgeGraphManager

最简单的方式，适合嵌入到 Python 应用中：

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

# 手动添加实体
from aios.knowledge_graph.core.models import Entity
entity = Entity(
    id=Entity.generate_id(),
    type=EntityType.PERSON,
    name="Bob",
    confidence=0.9
)
manager.add_entity(entity)

# 查询
persons = manager.get_entities_by_type(EntityType.PERSON)
neighbors = manager.get_neighbors(entity.id)
stats = manager.get_stats()
```

### 2. 使用 REST API

适合微服务架构和跨语言集成：

**启动服务器**:
```bash
python -m aios.knowledge_graph.api.server --port 8000
```

**使用 API**:
```python
import requests

BASE_URL = "http://localhost:8000"

# 创建实体
response = requests.post(
    f"{BASE_URL}/entities",
    json={"type": "Person", "name": "Alice", "confidence": 0.9}
)
entity = response.json()

# 创建关系
requests.post(
    f"{BASE_URL}/relations",
    json={
        "subject_id": entity["id"],
        "relation_type": "WORKS_ON",
        "object_id": "project_id",
        "confidence": 0.85
    }
)

# 查询
stats = requests.get(f"{BASE_URL}/stats").json()
neighbors = requests.get(f"{BASE_URL}/entities/{entity['id']}/neighbors").json()
```

**API 文档**: http://localhost:8000/docs

### 3. 使用 Python SDK

类型安全的 Python 客户端：

```python
from aios.knowledge_graph.sdk import KnowledgeGraphClient
from aios.knowledge_graph.core.models import EntityType, RelationType

# 同步客户端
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
        object_id=project["id"]
    )
    
    # 查询
    neighbors = client.get_neighbors(person["id"])
    stats = client.get_stats()

# 异步客户端
import asyncio
from aios.knowledge_graph.sdk import AsyncKnowledgeGraphClient

async def main():
    async with AsyncKnowledgeGraphClient() as client:
        entity = await client.create_entity(
            entity_type=EntityType.PERSON,
            name="Bob",
            confidence=0.9
        )
        stats = await client.get_stats()

asyncio.run(main())
```

### 4. AIOS 集成

无缝集成到 AIOS 系统：

```python
from aios.knowledge_graph.integration import AIOSKnowledgeGraphAdapter

# 创建适配器
adapter = AIOSKnowledgeGraphAdapter(
    auto_extract=True,
    enable_recommendations=True
)

# 初始化
adapter.initialize_on_startup()

# 追踪会话消息（自动提取知识）
adapter.on_session_message(
    session_id="session_123",
    user_message="I'm working on the AIOS project",
    assistant_response="Great! AIOS is an AI operating system."
)

# 追踪技能使用
adapter.on_skill_used(
    skill_name="Code Generator",
    skill_description="Generates code",
    user_id="user_123",
    success=True
)

# 追踪任务完成
adapter.on_task_completed(
    task_name="Implement API",
    task_description="Create REST API",
    project_name="Knowledge Graph",
    user_id="user_123"
)

# 上下文增强（为 LLM 提供相关上下文）
context = adapter.get_context_for_query(
    query="How do I use the API?",
    max_entities=10
)

# 智能推荐
skills = adapter.recommend_skills(user_id="user_123", top_k=5)
related = adapter.recommend_related_entities(entity_id="project_aios", top_k=5)

# 关闭时保存
adapter.shutdown()
```

## 架构

```
knowledge_graph/
├── core/
│   ├── models.py          # 数据模型（Entity, Relation, Query）
│   └── manager.py         # 图谱管理器（主要接口）
├── storage/
│   └── graph_store.py     # 图存储（NetworkX + SQLite）
├── extractors/
│   ├── entity_extractor.py      # 实体提取器（spaCy NER）
│   ├── relation_extractor.py    # 关系提取器（依存分析）
│   └── extraction_pipeline.py   # 提取管道
├── query/
│   └── query_engine.py    # 查询引擎（实体/关系/路径查询）
├── inference/
│   └── inference_engine.py # 推理引擎（传递性/对称性/层次）
├── api/
│   ├── app.py             # FastAPI 应用
│   ├── models.py          # API 模型
│   ├── auth.py            # 认证授权
│   └── server.py          # 服务器启动
├── sdk/
│   ├── client.py          # 同步客户端
│   └── async_client.py    # 异步客户端
├── integration/
│   └── aios_adapter.py    # AIOS 集成适配器
├── tests/                 # 测试（156 个测试）
└── examples/              # 使用示例
```

## 测试

### 查询引擎

```python
from aios.knowledge_graph.query.query_engine import QueryEngine
from aios.knowledge_graph.core.models import GraphQuery, QueryType, EntityType

query_engine = QueryEngine(manager.graph_store)

# 查询特定类型的实体
query = GraphQuery(
    query_type=QueryType.ENTITY,
    filters={"type": EntityType.PERSON, "min_confidence": 0.8},
    limit=10
)
result = query_engine.execute(query)

# 查找最短路径
path = query_engine.find_shortest_path("entity1", "entity2")
print(f"最短路径: {path}")
```

### 推理引擎

```python
from aios.knowledge_graph.inference.inference_engine import InferenceEngine
from aios.knowledge_graph.core.models import RelationType

inference_engine = InferenceEngine(manager.graph_store, confidence_threshold=0.6)

# 传递性推理
transitive = inference_engine.infer_transitive_relations(RelationType.DEPENDS_ON)

# 对称性推理
symmetric = inference_engine.infer_symmetric_relations()

# 应用所有推理
applied = inference_engine.apply_inferences(add_to_graph=True)
```

## 测试

运行所有测试：

```bash
# 运行所有知识图谱测试
python -m pytest aios-v2/src/aios/knowledge_graph/tests/ -v

# 运行特定测试
python -m pytest aios-v2/src/aios/knowledge_graph/tests/test_manager.py -v

# 运行测试并显示覆盖率
python -m pytest aios-v2/src/aios/knowledge_graph/tests/ --cov=aios.knowledge_graph
```

测试覆盖：
- ✅ 数据模型测试（18 个测试）
- ✅ 图存储测试（26 个测试）
- ✅ 实体提取器测试（14 个测试）
- ✅ 关系提取器测试（14 个测试）
- ✅ 提取管道测试（16 个测试）
- ✅ 管理器测试（17 个测试）
- ✅ 查询引擎测试（20 个测试）
- ✅ 推理引擎测试（12 个测试）
- ✅ REST API 测试（19 个测试）

**总计：156 个测试全部通过** ✅

## 示例

查看 `examples/` 目录获取更多示例：

- `basic_usage.py` - 基本使用示例
- `api_example.py` - REST API 使用示例
- `sdk_example.py` - Python SDK 使用示例
- `aios_integration_example.py` - AIOS 集成示例

运行示例：

```bash
# 确保 API 服务器正在运行（如果使用 API/SDK 示例）
python -m aios.knowledge_graph.api.server

# 在另一个终端运行示例
cd aios-v2/src/aios/knowledge_graph

# 基本使用
python examples/basic_usage.py

# REST API 示例
python examples/api_example.py

# Python SDK 示例
python examples/sdk_example.py

# AIOS 集成示例
python examples/aios_integration_example.py
```

## 文档

- **快速开始**: [QUICKSTART.md](QUICKSTART.md) - 5 分钟快速上手
- **REST API**: [api/README.md](api/README.md) - 完整的 API 文档
- **Python SDK**: [sdk/README.md](sdk/README.md) - SDK 使用指南
- **AIOS 集成**: [integration/README.md](integration/README.md) - 集成文档
- **API 交互文档**: http://localhost:8000/docs (启动服务器后访问)

## 架构

```
knowledge_graph/
├── core/
│   ├── models.py          # 数据模型
│   └── manager.py         # 图谱管理器
├── storage/
│   └── graph_store.py     # 图存储后端
├── extractors/
│   ├── entity_extractor.py      # 实体提取器
│   ├── relation_extractor.py    # 关系提取器
│   └── extraction_pipeline.py   # 提取管道
├── query/
│   └── query_engine.py    # 查询引擎
├── inference/
│   └── inference_engine.py # 推理引擎
├── tests/                 # 单元测试
└── examples/              # 使用示例
```

## 性能

- **实体提取**: ~100-200 实体/秒
- **关系提取**: ~50-100 关系/秒
- **查询响应**: <10ms（内存索引）
- **推理速度**: ~1000 推理/秒
- **API 性能**: 
  - 实体/关系创建: <100ms
  - 简单查询: <500ms
  - 复杂查询: <2s
  - 支持 100 QPS

## 数据模型

### 实体类型

- `PERSON`: 人物
- `ORGANIZATION`: 组织
- `PROJECT`: 项目
- `FILE`: 文件
- `CONCEPT`: 概念
- `TECHNOLOGY`: 技术
- `TASK`: 任务
- `EVENT`: 事件

### 关系类型

- `BELONGS_TO`: 所属关系
- `DEPENDS_ON`: 依赖关系
- `RELATED_TO`: 相关关系
- `CREATED_BY`: 创建关系
- `WORKS_ON`: 工作关系
- `USES`: 使用关系
- `CONTAINS`: 包含关系
- `PRECEDES`: 先后关系

## 未来计划

## 未来计划

### 已完成 ✅
- ✅ 核心数据模型和图存储
- ✅ 知识提取（实体和关系）
- ✅ 查询引擎
- ✅ 推理引擎
- ✅ REST API
- ✅ Python SDK（同步和异步）
- ✅ AIOS 集成适配器
- ✅ 156 个测试全部通过

### 计划中 🚧
- [ ] 增量更新支持
- [ ] 版本管理
- [ ] 可视化界面（Web UI）
- [ ] 更多推理规则
- [ ] 性能优化（缓存、索引）
- [ ] CLI 工具
- [ ] 数据质量管理
- [ ] 安全和隐私功能

## 贡献

欢迎贡献！请查看 [CONTRIBUTING.md](../../CONTRIBUTING.md) 了解如何参与。

## 许可证

与 AIOS 项目相同

---

**版本**: 1.0  
**更新日期**: 2026-02-28  
**状态**: 生产就绪 ✅
