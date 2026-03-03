# 知识图谱系统学习指南

## 第 1 步：理解基本概念

### 什么是知识图谱？

知识图谱是一种结构化的知识表示方法，由**实体**（节点）和**关系**（边）组成。

```
示例：
Alice (实体) --WORKS_ON--> Google (实体)
Alice (实体) --USES--> Python (实体)
```

### 核心组件

1. **实体 (Entity)**: 图中的节点，代表现实世界的对象
   - 类型：Person, Organization, Project, Technology 等
   - 属性：name, confidence, attributes

2. **关系 (Relation)**: 图中的边，连接两个实体
   - 类型：WORKS_ON, USES, BELONGS_TO 等
   - 属性：confidence, weight

3. **管理器 (Manager)**: 主要接口，管理整个图谱
   - 添加/查询/删除实体和关系
   - 知识提取
   - 持久化存储

---

## 第 2 步：创建第一个知识图谱

### 2.1 导入必要的模块

```python
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, EntityType, Relation, RelationType
```

### 2.2 创建管理器

```python
# 创建知识图谱管理器
manager = KnowledgeGraphManager(
    persist_path="data/my_graph.db",  # 持久化存储路径
    auto_save=True,                    # 自动保存
    enable_extraction=True             # 启用知识提取
)
```

**参数说明**:
- `persist_path`: SQLite 数据库文件路径，用于持久化存储
- `auto_save`: 是否在每次修改后自动保存
- `enable_extraction`: 是否启用从文本自动提取知识（需要 spaCy）

### 2.3 手动添加实体

```python
# 创建实体对象
alice = Entity(
    id=Entity.generate_id(),           # 自动生成 ID
    type=EntityType.PERSON,            # 实体类型：人物
    name="Alice",                      # 实体名称
    attributes={                       # 自定义属性
        "role": "Developer",
        "level": "Senior"
    },
    confidence=0.95                    # 置信度 (0.0-1.0)
)

# 添加到图谱
manager.add_entity(alice)
```

**实体类型**:
- `PERSON`: 人物
- `ORGANIZATION`: 组织/公司
- `PROJECT`: 项目
- `FILE`: 文件
- `CONCEPT`: 概念
- `TECHNOLOGY`: 技术/工具
- `TASK`: 任务
- `EVENT`: 事件

### 2.4 手动添加关系

```python
# 创建另一个实体
google = Entity(
    id=Entity.generate_id(),
    type=EntityType.ORGANIZATION,
    name="Google",
    confidence=0.98
)
manager.add_entity(google)

# 创建关系
relation = Relation(
    id=Relation.generate_id(),
    source_id=alice.id,                # 源实体 ID
    target_id=google.id,               # 目标实体 ID
    type=RelationType.WORKS_ON,        # 关系类型
    confidence=0.9,                    # 置信度
    is_inferred=False                  # 是否为推理得出
)

# 添加到图谱
manager.add_relation(relation)
```

**关系类型**:
- `WORKS_ON`: 工作于
- `USES`: 使用
- `BELONGS_TO`: 属于
- `DEPENDS_ON`: 依赖于
- `RELATED_TO`: 相关于
- `CREATED_BY`: 创建者
- `CONTAINS`: 包含
- `PRECEDES`: 先于

---

## 第 3 步：从文本自动提取知识

### 3.1 基本提取

```python
# 从文本提取知识
text = "Alice works at Google and uses Python for development."

# 自动提取实体和关系
entities, relations = manager.extract_from_text(text)

print(f"提取到 {len(entities)} 个实体")
for entity in entities:
    print(f"  - {entity.name} ({entity.type.value})")

print(f"提取到 {len(relations)} 个关系")
for relation in relations:
    print(f"  - {relation.type.value}")
```

**输出示例**:
```
提取到 3 个实体
  - Alice (Person)
  - Google (Organization)
  - Python (Technology)
提取到 2 个关系
  - WORKS_ON
  - USES
```

### 3.2 批量提取

```python
# 从多个文本批量提取
texts = [
    "Bob is a developer at Microsoft.",
    "Charlie uses Python and JavaScript.",
    "Diana works on the AIOS project."
]

results = manager.extract_from_texts(texts)

for i, (entities, relations) in enumerate(results):
    print(f"文本 {i+1}: {len(entities)} 实体, {len(relations)} 关系")
```

---

## 第 4 步：查询图谱

### 4.1 基本查询

```python
# 获取统计信息
stats = manager.get_stats()
print(f"实体总数: {stats['entity_count']}")
print(f"关系总数: {stats['relation_count']}")
print(f"实体类型分布: {stats['entity_types']}")

# 获取特定类型的实体
persons = manager.get_entities_by_type(EntityType.PERSON)
print(f"找到 {len(persons)} 个人物")

# 获取单个实体
entity = manager.get_entity(alice.id)
if entity:
    print(f"实体: {entity.name}")
```

### 4.2 查询邻居节点

```python
# 获取实体的所有邻居
neighbors = manager.get_neighbors(alice.id)
print(f"{alice.name} 的邻居:")
for neighbor in neighbors:
    print(f"  - {neighbor.name} ({neighbor.type.value})")

# 只获取特定关系类型的邻居
work_neighbors = manager.get_neighbors(
    alice.id,
    relation_type=RelationType.WORKS_ON
)
```

### 4.3 查找路径

```python
# 查找两个实体之间的路径
paths = manager.find_path(alice.id, python.id, max_depth=3)

if paths:
    print(f"找到 {len(paths)} 条路径")
    for path in paths:
        print(f"  路径: {' -> '.join(path)}")
```

### 4.4 使用查询引擎

```python
from aios.knowledge_graph.query.query_engine import QueryEngine
from aios.knowledge_graph.core.models import GraphQuery, QueryType

# 创建查询引擎
query_engine = QueryEngine(manager.graph_store)

# 查询所有实体
query = GraphQuery(
    query_type=QueryType.ENTITY,
    filters={"type": EntityType.PERSON},
    limit=10,
    offset=0
)
result = query_engine.execute(query)

print(f"查询到 {len(result.entities)} 个实体")

# 按名称查找
entities = query_engine.find_entities_by_name("Alice")

# 查找最短路径
path = query_engine.find_shortest_path(alice.id, google.id)
```

---

## 第 5 步：使用推理引擎

### 5.1 基本推理

```python
from aios.knowledge_graph.inference.inference_engine import InferenceEngine

# 创建推理引擎
inference_engine = InferenceEngine(
    manager.graph_store,
    confidence_threshold=0.5,  # 最低置信度阈值
    max_depth=3                # 最大推理深度
)

# 执行所有推理
inferred_relations = inference_engine.infer_all()

print(f"推理出 {len(inferred_relations)} 个新关系")
```

### 5.2 推理类型

#### 传递性推理
```python
# 如果 A -> B 且 B -> C，则推理 A -> C
# 适用于: DEPENDS_ON, CONTAINS, PRECEDES

transitive = inference_engine.infer_transitive_relations(
    RelationType.DEPENDS_ON
)
```

#### 对称性推理
```python
# 如果 A <-> B，则推理 B <-> A
# 适用于: RELATED_TO

symmetric = inference_engine.infer_symmetric_relations()
```

#### 层次推理
```python
# 基于 BELONGS_TO 和 CONTAINS 关系的层次推理

hierarchical = inference_engine.infer_hierarchical_relations()
```

### 5.3 应用推理结果

```python
# 将推理结果添加到图谱
applied = inference_engine.apply_inferences(add_to_graph=True)

print(f"应用了 {len(applied)} 个推理关系")

# 获取推理统计
stats = inference_engine.get_inference_stats()
print(f"总推理数: {stats['total_inferred']}")
print(f"平均置信度: {stats['avg_confidence']:.2f}")
```

---

## 第 6 步：持久化和导入导出

### 6.1 自动持久化

```python
# 如果 auto_save=True，每次修改都会自动保存
manager = KnowledgeGraphManager(
    persist_path="data/my_graph.db",
    auto_save=True
)

# 添加实体会自动保存
manager.add_entity(entity)
```

### 6.2 手动保存和加载

```python
# 手动保存
manager.save()

# 手动加载
manager.load()
```

### 6.3 导出为 JSON

```python
# 导出整个图谱
manager.export_to_file("export.json")

# 导出为字典
data = manager.to_dict()
```

### 6.4 从 JSON 导入

```python
# 从文件导入
manager.import_from_file("export.json")

# 从字典导入
manager.from_dict(data)
```

---

## 第 7 步：实际应用示例

### 示例 1: 构建团队知识图谱

```python
# 创建管理器
manager = KnowledgeGraphManager(enable_extraction=True)

# 添加团队成员
alice = Entity(id="alice", type=EntityType.PERSON, name="Alice", confidence=1.0)
bob = Entity(id="bob", type=EntityType.PERSON, name="Bob", confidence=1.0)
manager.add_entity(alice)
manager.add_entity(bob)

# 添加项目
project = Entity(id="proj1", type=EntityType.PROJECT, name="AIOS", confidence=1.0)
manager.add_entity(project)

# 添加技术栈
python = Entity(id="python", type=EntityType.TECHNOLOGY, name="Python", confidence=1.0)
manager.add_entity(python)

# 建立关系
manager.add_relation(Relation(
    id="r1", source_id="alice", target_id="proj1",
    type=RelationType.WORKS_ON, confidence=1.0
))
manager.add_relation(Relation(
    id="r2", source_id="bob", target_id="proj1",
    type=RelationType.WORKS_ON, confidence=1.0
))
manager.add_relation(Relation(
    id="r3", source_id="proj1", target_id="python",
    type=RelationType.USES, confidence=1.0
))

# 查询项目团队
team = manager.get_neighbors("proj1", direction="in")
print(f"项目团队: {[m.name for m in team]}")

# 查询项目技术栈
tech = manager.get_neighbors("proj1", relation_type=RelationType.USES)
print(f"技术栈: {[t.name for t in tech]}")
```

### 示例 2: 从文档构建知识库

```python
# 从多个文档提取知识
documents = [
    "Alice is the lead developer on the AIOS project.",
    "Bob works with Alice on implementing the knowledge graph.",
    "The project uses Python and FastAPI for the backend.",
    "Charlie is responsible for testing and documentation."
]

# 批量提取
for doc in documents:
    manager.extract_from_text(doc)

# 查看结果
stats = manager.get_stats()
print(f"从 {len(documents)} 个文档提取:")
print(f"  实体: {stats['entity_count']}")
print(f"  关系: {stats['relation_count']}")

# 查询特定信息
developers = manager.get_entities_by_type(EntityType.PERSON)
print(f"开发者: {[d.name for d in developers]}")
```

---

## 第 8 步：常见模式和最佳实践

### 8.1 错误处理

```python
try:
    entity = manager.get_entity("nonexistent_id")
    if entity is None:
        print("实体不存在")
except Exception as e:
    print(f"错误: {e}")
```

### 8.2 批量操作

```python
# 批量添加实体
entities = [
    Entity(id=f"e{i}", type=EntityType.PERSON, name=f"Person{i}", confidence=0.9)
    for i in range(10)
]

for entity in entities:
    manager.add_entity(entity)
```

### 8.3 清理图谱

```python
# 清空整个图谱
manager.clear()

# 删除特定实体（会同时删除相关关系）
manager.delete_entity(entity_id)

# 删除特定关系
manager.delete_relation(relation_id)
```

### 8.4 性能优化

```python
# 关闭自动保存以提高批量操作性能
manager = KnowledgeGraphManager(auto_save=False)

# 批量操作
for i in range(1000):
    manager.add_entity(...)

# 最后手动保存一次
manager.save()
```

---

## 第 9 步：调试和监控

### 9.1 查看图谱状态

```python
# 获取详细统计
stats = manager.get_stats()
print(f"实体数: {stats['entity_count']}")
print(f"关系数: {stats['relation_count']}")
print(f"实体类型: {stats['entity_types']}")
print(f"关系类型: {stats['relation_types']}")
print(f"孤立节点: {stats.get('isolated_nodes', 0)}")
```

### 9.2 验证数据质量

```python
# 检查低置信度实体
all_entities = []
for entity_type in EntityType:
    all_entities.extend(manager.get_entities_by_type(entity_type))

low_confidence = [e for e in all_entities if e.confidence < 0.5]
print(f"低置信度实体: {len(low_confidence)}")

# 检查孤立节点
for entity in all_entities:
    neighbors = manager.get_neighbors(entity.id)
    if not neighbors:
        print(f"孤立节点: {entity.name}")
```

---

## 第 10 步：下一步学习

### 学习路径

1. ✅ **基本使用** - 你现在在这里
2. ⏭️ **REST API** - 学习如何通过 API 访问
3. ⏭️ **Python SDK** - 学习如何使用 SDK
4. ⏭️ **AIOS 集成** - 学习如何集成到 AIOS

### 推荐资源

- **快速开始**: `QUICKSTART.md`
- **API 文档**: `api/README.md`
- **SDK 文档**: `sdk/README.md`
- **集成文档**: `integration/README.md`
- **示例代码**: `examples/` 目录

### 实践项目建议

1. **个人知识库**: 从笔记中提取知识
2. **团队协作图谱**: 追踪团队成员和项目
3. **技术栈管理**: 管理项目使用的技术
4. **文档知识图谱**: 从文档构建知识库

---

## 常见问题

### Q1: spaCy 模型未安装怎么办？

```bash
# 安装 spaCy
pip install spacy

# 下载英文模型
python -m spacy download en_core_web_sm
```

### Q2: 如何支持中文？

```bash
# 下载中文模型
python -m spacy download zh_core_web_sm

# 在代码中指定模型
# 需要修改 EntityExtractor 和 RelationExtractor 的 model 参数
```

### Q3: 图谱太大怎么办？

- 定期清理低置信度数据
- 删除孤立节点
- 使用分页查询
- 考虑使用专业图数据库（如 Neo4j）

### Q4: 如何提高提取准确度？

- 使用更大的 spaCy 模型（如 `en_core_web_lg`）
- 调整置信度阈值
- 添加自定义提取规则
- 人工审核和修正

---

## 总结

你已经学会了：

- ✅ 创建和管理知识图谱
- ✅ 手动添加实体和关系
- ✅ 从文本自动提取知识
- ✅ 查询和遍历图谱
- ✅ 使用推理引擎
- ✅ 持久化和导入导出
- ✅ 实际应用示例

**下一步**: 运行 `examples/basic_usage.py` 并尝试修改代码！

```bash
python aios-v2/src/aios/knowledge_graph/examples/basic_usage.py
```

---

**版本**: 1.0  
**更新日期**: 2026-02-28  
**难度**: 入门 → 进阶
