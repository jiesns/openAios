# 🧠 AIOS v2 知识图谱可视化使用指南

## 📋 目录

1. [什么是知识图谱](#什么是知识图谱)
2. [访问可视化界面](#访问可视化界面)
3. [界面功能介绍](#界面功能介绍)
4. [使用场景](#使用场景)
5. [操作指南](#操作指南)
6. [API 使用](#api-使用)
7. [常见问题](#常见问题)

---

## 🎯 什么是知识图谱

知识图谱是一种结构化的知识表示方法，它将现实世界中的实体（人、组织、概念等）及其之间的关系以图的形式组织起来。

### 核心概念

- **实体 (Entity)**: 知识图谱中的节点，代表现实世界中的对象
  - 人物 (Person)
  - 组织 (Organization)
  - 项目 (Project)
  - 文件 (File)
  - 概念 (Concept)
  - 技术 (Technology)
  - 任务 (Task)
  - 事件 (Event)

- **关系 (Relation)**: 连接实体的边，表示实体之间的联系
  - 属于 (BELONGS_TO)
  - 依赖 (DEPENDS_ON)
  - 关联 (RELATED_TO)
  - 创建者 (CREATED_BY)
  - 工作于 (WORKS_ON)
  - 为...工作 (WORKS_FOR)
  - 使用 (USES)
  - 包含 (CONTAINS)
  - 先于 (PRECEDES)
  - 管理 (MANAGES)
  - 贡献于 (CONTRIBUTES_TO)
  - 实现 (IMPLEMENTS)
  - 部分 (PART_OF)

### 应用价值

1. **知识组织**: 结构化存储和管理知识
2. **关系发现**: 发现实体之间的隐藏联系
3. **智能推理**: 基于已知关系推导新知识
4. **可视化展示**: 直观展示复杂的知识网络

---

## 🌐 访问可视化界面

### 方法 1: 浏览器直接访问

打开浏览器，访问：
\\\
http://localhost:8000/visualization
\\\

### 方法 2: 使用 PowerShell

\\\powershell
start http://localhost:8000/visualization
\\\

### 方法 3: 查看 API 文档

\\\
http://localhost:8000/docs
\\\

---

## 🎨 界面功能介绍

### 1. 主要区域

#### 左侧控制面板
- **搜索功能**: 搜索实体和关系
- **筛选选项**: 按类型筛选实体
- **布局控制**: 调整图谱布局
- **显示设置**: 控制标签显示

#### 中央画布
- **图谱显示**: 展示知识图谱
- **交互操作**: 拖拽、缩放、点击
- **节点高亮**: 鼠标悬停高亮
- **关系显示**: 显示连接关系

#### 底部统计
- **实体数量**: 当前图谱中的实体总数
- **关系数量**: 实体之间的关系总数
- **类型分布**: 各类型实体的数量

### 2. 交互功能

#### 鼠标操作
- **左键拖拽**: 移动节点
- **滚轮**: 缩放画布
- **右键**: 显示上下文菜单
- **双击**: 查看节点详情

#### 键盘快捷键
- **Ctrl + F**: 搜索
- **Ctrl + +**: 放大
- **Ctrl + -**: 缩小
- **Ctrl + 0**: 重置视图
- **Space**: 暂停/继续布局

### 3. 节点颜色说明

| 颜色 | 实体类型 | 说明 |
|------|---------|------|
| 🔵 蓝色 | Person | 人物 |
| 🔴 红色 | Organization | 组织 |
| 🟢 绿色 | Project | 项目 |
| 🟠 橙色 | File | 文件 |
| 🟣 紫色 | Concept | 概念 |
| 🔷 青色 | Technology | 技术 |
| ⚫ 黑色 | Task | 任务 |
| 🟤 棕色 | Event | 事件 |

---

## 💡 使用场景

### 场景 1: 项目知识管理

**用途**: 管理项目相关的所有知识

**示例**:
\\\
项目 A
├── 创建者: 张三
├── 使用技术: Python, FastAPI
├── 依赖项目: 项目 B
└── 相关文档: README.md
\\\

**操作**:
1. 添加项目实体
2. 添加相关人员、技术、文档
3. 建立关系连接
4. 可视化查看项目全貌

### 场景 2: 团队协作网络

**用途**: 展示团队成员之间的协作关系

**示例**:
\\\
张三 --参与--> 项目 A  (WORKS_ON)
李四 --参与--> 项目 A  (WORKS_ON)
张三 --创建--> 文档 X  (CREATED_BY)
李四 --使用--> 文档 X  (USES)
\\\

**价值**:
- 发现协作模式
- 识别关键人物
- 优化团队结构

### 场景 3: 技术栈分析

**用途**: 分析项目使用的技术栈及其依赖

**示例**:
\\\
项目 A
├── 使用: Python 3.11
├── 使用: FastAPI
├── 使用: PostgreSQL
└── FastAPI --依赖--> Python
\\\

**价值**:
- 技术选型参考
- 依赖关系管理
- 技术债务识别

### 场景 4: 知识传承

**用途**: 记录和传承组织知识

**示例**:
\\\
概念: 微服务架构
├── 相关技术: Docker, Kubernetes
├── 相关项目: 项目 A, 项目 B
├── 相关文档: 架构设计文档
└── 专家: 张三
\\\

**价值**:
- 知识不流失
- 新人快速上手
- 专家经验共享

---

## 📖 操作指南

### 1. 添加实体

#### 使用 API
\\\python
import requests

# 添加人物实体
response = requests.post(
    'http://localhost:8000/entities',
    json={
        'name': '张三',
        'type': 'PERSON',
        'attributes': {
            'role': '开发工程师',
            'email': 'zhangsan@example.com'
        }
    }
)

entity_id = response.json()['id']
print(f'实体 ID: {entity_id}')
\\\

#### 使用 Python SDK
\\\python
from aios.knowledge_graph import KnowledgeGraphManager

kg = KnowledgeGraphManager()

# 添加实体
entity = kg.add_entity(
    name='张三',
    entity_type='Person',
    properties={'role': '开发工程师'}
)
\\\

### 2. 添加关系

\\\python
# 添加关系
response = requests.post(
    'http://localhost:8000/relations',
    json={
        'subject_id': 'entity_1',
        'object_id': 'entity_2',
        'relation_type': 'CREATED'
    }
)
\\\

### 3. 查询实体

\\\python
# 查询所有人物
response = requests.get(
    'http://localhost:8000/entities',
    params={'type': 'PERSON'}
)

entities = response.json()
for entity in entities:
    print(f'{entity["name"]}: {entity["attributes"]}')
\\\

### 4. 搜索实体

\\\python
# 获取所有实体并搜索
response = requests.get('http://localhost:8000/entities')
entities = response.json()

# 在客户端过滤
results = [e for e in entities if '张三' in e['name']]
\\\

### 5. 获取可视化数据

\\\python
# 获取图谱数据用于可视化
response = requests.get(
    'http://localhost:8000/visualization/graph',
    params={'max_nodes': 100}
)

graph_data = response.json()
print(f'节点数: {len(graph_data["nodes"])}')
print(f'边数: {len(graph_data["edges"])}')
\\\

---

## 🔧 API 使用

### 基础 API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | /entities | 获取所有实体 |
| POST | /entities | 创建实体 |
| GET | /entities/{id} | 获取单个实体 |
| DELETE | /entities/{id} | 删除实体 |
| GET | /relations | 获取所有关系 |
| POST | /relations | 创建关系 |
| DELETE | /relations/{id} | 删除关系 |
| GET | /visualization/graph | 获取可视化数据 |
| GET | /stats | 获取统计信息 |

### 完整示例

\\\python
import requests

BASE_URL = 'http://localhost:8000'

# 1. 创建项目实体
project = requests.post(
    f'{BASE_URL}/entities',
    json={
        'name': 'AIOS v2',
        'type': 'PROJECT',
        'attributes': {
            'description': 'AI Operating System',
            'status': 'active'
        }
    }
).json()

# 2. 创建人物实体
person = requests.post(
    f'{BASE_URL}/entities',
    json={
        'name': '张三',
        'type': 'PERSON',
        'attributes': {
            'role': '项目负责人'
        }
    }
).json()

# 3. 建立关系
relation = requests.post(
    f'{BASE_URL}/relations',
    json={
        'subject_id': person['id'],
        'object_id': project['id'],
        'relation_type': 'MANAGES'
    }
).json()

# 4. 查询图谱
graph = requests.get(
    f'{BASE_URL}/visualization/graph',
    params={'max_nodes': 50}
).json()

print(f'创建了 {len(graph["nodes"])} 个节点')
print(f'创建了 {len(graph["edges"])} 条关系')
\\\

---

## ❓ 常见问题

### Q1: 为什么看不到任何节点？

**A**: 可能是因为知识图谱中还没有数据。

**解决方法**:
1. 使用 API 添加一些测试数据
2. 刷新页面
3. 检查浏览器控制台是否有错误

### Q2: 如何导入现有数据？

**A**: 可以使用批量导入 API

\\\python
# 批量导入实体
entities = [
    {'name': '实体1', 'type': 'PERSON'},
    {'name': '实体2', 'type': 'PROJECT'},
]

for entity in entities:
    requests.post(f'{BASE_URL}/entities', json=entity)
\\\

### Q3: 如何导出图谱数据？

**A**: 使用可视化 API 获取数据

\\\python
import json

response = requests.get(f'{BASE_URL}/visualization/graph')
data = response.json()

# 保存到文件
with open('graph_data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
\\\

### Q4: 图谱太大，加载很慢怎么办？

**A**: 使用筛选和分页

\\\python
# 只加载特定类型的实体
response = requests.get(
    f'{BASE_URL}/visualization/graph',
    params={
        'entity_type': 'PERSON',
        'max_nodes': 50
    }
)
\\\

### Q5: 如何自定义节点样式？

**A**: 修改可视化配置文件

编辑 \src/aios/knowledge_graph/visualization/app.js\，修改样式配置。

---

## 🎓 最佳实践

### 1. 命名规范

- **实体名称**: 使用清晰、唯一的名称
- **属性键**: 使用小写字母和下划线
- **关系类型**: 使用大写字母和下划线

### 2. 数据组织

- 定期清理无用实体
- 保持关系的一致性
- 使用属性存储详细信息

### 3. 性能优化

- 限制单次查询的节点数量
- 使用索引加速搜索
- 定期备份数据

### 4. 安全建议

- 不要在属性中存储敏感信息
- 使用 API 密钥保护接口
- 定期审计数据访问

---

## 📚 相关资源

- **API 文档**: http://localhost:8000/docs
- **源代码**: \src/aios/knowledge_graph/\
- **学习指南**: \src/aios/knowledge_graph/LEARNING_GUIDE.md\
- **示例代码**: \examples/integrated/\

---

## 🎯 总结

知识图谱可视化是 AIOS v2 的核心功能之一，它提供了：

✅ **直观的可视化界面** - 图形化展示知识网络  
✅ **强大的 API** - 灵活的数据操作  
✅ **丰富的交互** - 多种操作方式  
✅ **实用的场景** - 适用于多种应用  

开始使用知识图谱，让您的知识管理更加智能和高效！

---

**更新时间**: 2026-03-02  
**版本**: 1.0.0  
**维护者**: Kiro AI
