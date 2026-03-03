# 🚀 AIOS v1.0.0 - AI Operating System

**Version**: 1.0.0  
**Release Date**: 2026-03-03  
**Status**: Production Ready ✅

一个功能完整的 AI 操作系统框架，提供知识图谱管理、多平台聊天、企业监控等核心能力。

---

## ✨ 核心特性

- 🧠 **知识图谱系统** - 实体关系管理、可视化、智能推理
- 💬 **多平台聊天** - 支持 6+ 平台（Telegram, WhatsApp, Slack, Line, Discord, 微信）
- 📊 **企业级监控** - Prometheus 指标、告警系统、健康检查
- 🔄 **跨平台同步** - 4 种同步模式、用户映射、消息过滤
- 🤖 **LLM 集成** - OpenAI GPT-4、Anthropic Claude
- 🎨 **可视化界面** - 交互式知识图谱展示
- 🔐 **安全性** - 4 级权限、配对机制、审计日志

---

## 🎯 快速开始

### 1. 测试系统

```bash
# 简单测试
python start_simple.py

# 模块导入测试
python test_import.py
```

### 2. 启动完整系统

```bash
# 启动主系统
python start.py
```

### 3. 访问服务

- **知识图谱**: http://localhost:8000/visualization
- **API 文档**: http://localhost:8000/docs
- **HTTP API**: http://localhost:18080

### 2. 运行示例

```bash
# 项目管理示例
python examples/my_first_app.py

# 学习路径示例
python examples/learning_path_app.py
```

### 3. 访问界面

- **可视化界面**: http://localhost:8000/visualization
- **API 文档**: http://localhost:8000/docs
- **主系统**: http://localhost:18080

---

## 📚 文档

### 🎯 开始使用
- **[开始使用.md](开始使用.md)** - 👈 从这里开始！
- **[文档导航.md](文档导航.md)** - 快速找到需要的文档

### 快速入门
- [5分钟入门教程](5分钟入门教程.md) - 最快上手
- [系统状态与快速开始](系统状态与快速开始.md) - 系统概览

### 完整指南
- [AIOS v2 能力说明](AIOS_v2_能力说明.md) - 功能介绍
- [完整使用指南](完整使用指南.md) - 详细教程
- [知识图谱指南](KNOWLEDGE_GRAPH_GUIDE.md) - 图谱详解

### 开发文档
- [示例应用开发](examples/README.md) - 开发指南
- [快速参考](快速参考.md) - API 速查

### 项目信息
- [项目完成总结](项目完成总结.md) - 项目总结

---

## 💻 示例应用

### 1. 项目管理系统
```bash
python examples/my_first_app.py
```
管理项目、团队、任务和技术栈

### 2. 学习路径规划器
```bash
python examples/learning_path_app.py
```
创建学习路径，管理学习资源

### 3. Web 管理面板
```bash
open examples/web_dashboard.html
```
图形化管理界面，实时统计

---

## 🔧 API 使用

### 创建实体

```python
import requests

response = requests.post('http://localhost:8000/entities', json={
    'name': '我的项目',
    'type': 'Project',
    'attributes': {'status': 'active'}
})

entity = response.json()
print(f"创建成功: {entity['name']}")
```

### 建立关系

```python
response = requests.post('http://localhost:8000/relations', json={
    'subject_id': 'entity_id_1',
    'object_id': 'entity_id_2',
    'relation_type': 'WORKS_ON'
})
```

### 查询数据

```python
# 获取所有实体
entities = requests.get('http://localhost:8000/entities').json()

# 按类型查询
projects = requests.get('http://localhost:8000/entities', 
                       params={'type': 'Project'}).json()
```

---

## 🎨 支持的实体类型

| 类型 | 说明 | 使用场景 |
|------|------|---------|
| Person | 人物 | 团队成员、用户 |
| Organization | 组织 | 公司、部门、团队 |
| Project | 项目 | 项目、产品 |
| Technology | 技术 | 编程语言、框架 |
| File | 文件 | 文档、代码 |
| Concept | 概念 | 知识点、理论 |
| Task | 任务 | 待办事项 |
| Event | 事件 | 会议、里程碑 |

---

## 🔗 支持的关系类型

- `MANAGES` - 管理
- `WORKS_ON` - 工作于
- `USES` - 使用
- `DEPENDS_ON` - 依赖
- `RELATED_TO` - 关联
- `BELONGS_TO` - 属于
- `PART_OF` - 部分
- `CREATED_BY` - 创建者

[查看完整列表](AIOS_v2_能力说明.md#支持的关系类型)

---

## 📊 项目统计

- **代码行数**: 30,894 行
- **测试数量**: 188 个
- **测试通过率**: 100% ✅
- **核心模块**: 10 个
- **示例应用**: 3 个
- **文档数量**: 10+ 篇

---

## 🛠️ 技术栈

- **后端**: Python, FastAPI
- **数据库**: SQLite, ChromaDB
- **可视化**: Cytoscape.js
- **测试**: pytest
- **文档**: Markdown

---

## 📖 应用场景

### 项目管理
管理项目、团队、任务，追踪进度

### 知识管理
组织文档、概念，建立知识网络

### 学习规划
规划学习路径，管理学习资源

### 技术栈管理
记录技术依赖，可视化架构

### 组织架构
管理部门人员，建立汇报关系

---

## 🎓 学习路径

### 第 1 天：快速入门
1. 阅读 [5分钟入门教程](5分钟入门教程.md)
2. 运行示例应用
3. 访问可视化界面

### 第 2-3 天：深入学习
1. 阅读 [能力说明](AIOS_v2_能力说明.md)
2. 学习 API 文档
3. 开发简单应用

### 第 4-7 天：实战开发
1. 阅读 [完整使用指南](完整使用指南.md)
2. 开发完整应用
3. 集成到项目

---

## 💡 开发模板

```python
#!/usr/bin/env python3
import requests

class MyApp:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
    
    def add_entity(self, name, entity_type, attributes=None):
        response = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': name,
                'type': entity_type,
                'attributes': attributes or {}
            }
        )
        return response.json()
    
    def add_relation(self, subject_id, object_id, relation_type):
        response = requests.post(
            f'{self.base_url}/relations',
            json={
                'subject_id': subject_id,
                'object_id': object_id,
                'relation_type': relation_type
            }
        )
        return response.json()

if __name__ == '__main__':
    app = MyApp()
    
    # 你的应用逻辑
    entity = app.add_entity('测试', 'Project', {'status': 'active'})
    print(f"创建成功: {entity['name']}")
```

---

## 🔍 常见问题

### 如何启动服务？
```bash
python start.py  # 主系统
python start_visualization.py  # 知识图谱
```

### 如何查看数据？
访问 http://localhost:8000/visualization

### 如何清空数据？
```bash
rm data/knowledge_graph.db
```

### 如何备份数据？
```bash
cp data/knowledge_graph.db data/backups/backup_$(date +%Y%m%d).db
```

---

## 📦 项目结构

```
aios-v2/
├── src/aios/              # 核心代码
│   ├── knowledge_graph/   # 知识图谱
│   ├── adapters/          # 适配器
│   ├── monitoring/        # 监控
│   ├── scheduler/         # 调度器
│   └── ...
├── examples/              # 示例应用
│   ├── my_first_app.py
│   ├── learning_path_app.py
│   └── web_dashboard.html
├── tests/                 # 测试代码
├── docs/                  # 文档
├── data/                  # 数据目录
└── config.yaml            # 配置文件
```

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

---

## 📄 许可证

MIT License

---

## 🎉 开始使用

```bash
# 1. 启动服务
python start_visualization.py

# 2. 运行示例
python examples/my_first_app.py

# 3. 访问界面
open http://localhost:8000/visualization
```

**祝你使用愉快！** 🚀

---

**更新时间**: 2026-03-02  
**版本**: 2.0.0
