# AIOS 知识图谱可视化系统

交互式 Web 界面，用于可视化和探索 AIOS 知识图谱。

## 功能特性

### 核心功能
- 🎨 **交互式图形可视化** - 基于 Cytoscape.js 的力导向图
- 🔍 **节点和边详情** - 点击查看实体和关系的详细信息
- 📊 **实时统计** - 显示节点数、边数和选中元素
- 🎯 **多种布局算法** - 力导向、圆形、网格、同心圆布局
- 🎨 **类型着色** - 不同实体类型使用不同颜色
- 💾 **导出图片** - 将图谱导出为 PNG 图片

### 交互操作
- **点击节点/边** - 查看详细信息
- **拖拽节点** - 调整节点位置
- **滚轮缩放** - 放大/缩小视图
- **拖拽背景** - 平移视图
- **框选** - 按住 Shift 键框选多个节点

## 快速开始

### 1. 启动 API 服务器

首先启动知识图谱 API 服务器：

```bash
cd aios-v2
python -m uvicorn src.aios.knowledge_graph.api.app:app --reload --port 8000
```

### 2. 启动可视化服务器

在新的终端窗口中启动可视化服务器：

```bash
cd aios-v2/src/aios/knowledge_graph/visualization
python server.py
```

### 3. 访问界面

在浏览器中打开：
```
http://localhost:8080
```

## 使用指南

### 加载图谱

1. 确保 API 服务器正在运行（默认 `http://localhost:8000`）
2. 在侧边栏设置 API 地址和最大节点数
3. 点击"加载图谱"按钮

### 查看详情

- **节点详情**：点击任意节点查看其 ID、类型、置信度、邻居数等信息
- **关系详情**：点击任意边查看源节点、目标节点、关系类型等信息

### 调整布局

在侧边栏选择不同的布局算法：
- **力导向布局** (推荐) - 自动优化节点位置，减少边交叉
- **圆形布局** - 节点排列成圆形
- **网格布局** - 节点排列成网格
- **同心圆布局** - 根据节点度数排列成同心圆

### 工具栏功能

- **适应窗口** - 调整视图以显示所有节点
- **居中显示** - 将图谱居中
- **放大/缩小** - 调整缩放级别
- **切换标签** - 显示/隐藏节点和边的标签

### 导出图片

点击"导出图片"按钮将当前视图保存为 PNG 图片。

## 实体类型颜色

| 类型 | 颜色 | 说明 |
|------|------|------|
| Person | 🔵 蓝色 | 人物实体 |
| Organization | 🔴 红色 | 组织机构 |
| Project | 🟢 绿色 | 项目 |
| File | 🟠 橙色 | 文件 |
| Concept | 🟣 紫色 | 概念 |
| Technology | 🔷 青色 | 技术 |

## 技术栈

- **前端框架**: 原生 HTML/CSS/JavaScript
- **图形库**: Cytoscape.js 3.28.1
- **布局算法**: Cytoscape COSE-Bilkent
- **后端**: Python HTTP Server
- **API**: FastAPI (知识图谱 API)

## 配置选项

### API 地址
默认: `http://localhost:8000`

如果 API 服务器运行在不同的地址或端口，请在侧边栏更新 API 地址。

### 最大节点数
默认: 100

控制一次加载的最大节点数。较大的值可能影响性能。

### 可视化服务器端口
默认: 8080

在 `server.py` 中修改 `PORT` 变量来更改端口：

```python
PORT = 8080  # 修改为其他端口
```

## 故障排除

### 无法加载图谱

1. **检查 API 服务器**
   ```bash
   curl http://localhost:8000/health
   ```
   应该返回 `{"status": "healthy"}`

2. **检查 CORS 设置**
   API 服务器已配置允许所有来源的请求

3. **查看浏览器控制台**
   按 F12 打开开发者工具，查看错误信息

### 图谱显示空白

1. **确认有数据**
   访问 `http://localhost:8000/stats` 检查是否有实体和关系

2. **增加最大节点数**
   如果图谱很大，尝试增加最大节点数

3. **重新加载**
   点击"加载图谱"按钮重新加载

### 性能问题

1. **减少节点数**
   降低最大节点数设置

2. **使用简单布局**
   切换到圆形或网格布局

3. **关闭标签**
   点击"切换标签"隐藏文本标签

## 示例数据

如果图谱为空，可以运行演示脚本添加示例数据：

```bash
cd aios-v2
python demo.py
```

或者使用 API 添加数据：

```python
from aios.knowledge_graph import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType

# 创建管理器
kg = KnowledgeGraphManager()

# 添加实体
person = Entity(
    id="person_1",
    type=EntityType.PERSON,
    name="张三",
    confidence=0.95
)
kg.add_entity(person)

org = Entity(
    id="org_1",
    type=EntityType.ORGANIZATION,
    name="AIOS 团队",
    confidence=0.98
)
kg.add_entity(org)

# 添加关系
relation = Relation(
    id="rel_1",
    source_id="person_1",
    target_id="org_1",
    type=RelationType.WORKS_FOR,
    confidence=0.90
)
kg.add_relation(relation)

# 保存
kg.save()
```

## 开发

### 修改样式

编辑 `index.html` 中的 `<style>` 部分。

### 修改功能

编辑 `app.js` 添加新功能或修改现有行为。

### 添加新布局

在 `app.js` 的 `applyLayout()` 函数中添加新的布局选项。

## 未来计划

- [ ] 搜索和过滤功能
- [ ] 节点分组和聚类
- [ ] 时间轴视图
- [ ] 3D 可视化
- [ ] 协作编辑
- [ ] 导出为其他格式 (SVG, JSON)
- [ ] 自定义样式主题
- [ ] 快捷键支持

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。
