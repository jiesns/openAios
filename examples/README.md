# 🚀 AIOS v2 自定义应用开发示例

本目录包含多个完整的示例应用，展示如何基于 AIOS v2 开发自定义应用。

---

## 📋 示例列表

### 1. 项目管理系统 (`my_first_app.py`)

**功能**:
- 创建和管理项目
- 添加团队成员
- 分配任务
- 记录技术栈

**运行方式**:
```bash
# 演示模式
python examples/my_first_app.py

# 交互模式
python examples/my_first_app.py interactive
```

**特点**:
- ✅ 完整的项目管理功能
- ✅ 交互式命令行界面
- ✅ 自动建立实体关系
- ✅ 可视化项目结构

### 2. 学习路径规划器 (`learning_path_app.py`)

**功能**:
- 创建学习路径
- 管理学习概念
- 建立依赖关系
- 添加学习资源

**运行方式**:
```bash
# Web 开发路径
python examples/learning_path_app.py

# AI 学习路径
python examples/learning_path_app.py ai
```

**特点**:
- ✅ 自动建立学习依赖
- ✅ 支持多种学习路径
- ✅ 资源管理
- ✅ 可视化学习路线

### 3. Web 管理面板 (`web_dashboard.html`)

**功能**:
- 图形化管理界面
- 实时统计数据
- 添加实体和关系
- 导出数据

**使用方式**:
```bash
# 直接在浏览器中打开
open examples/web_dashboard.html
```

**特点**:
- ✅ 美观的 UI 界面
- ✅ 实时数据更新
- ✅ 无需安装依赖
- ✅ 完整的 CRUD 操作

---

## 🎯 快速开始

### 步骤 1: 确保服务运行

```bash
# 启动知识图谱服务
python start_visualization.py
```

### 步骤 2: 运行示例

```bash
# 运行项目管理示例
python examples/my_first_app.py

# 运行学习路径示例
python examples/learning_path_app.py

# 打开 Web 面板
open examples/web_dashboard.html
```

### 步骤 3: 查看可视化

访问 http://localhost:8000/visualization 查看创建的知识图谱

---

## 💡 开发自己的应用

### 基础模板

```python
#!/usr/bin/env python3
"""
我的自定义应用
"""

import requests
from typing import Dict, List

class MyApp:
    def __init__(self, base_url: str = 'http://localhost:8000'):
        self.base_url = base_url
    
    def add_entity(self, name: str, entity_type: str, attributes: Dict = None) -> Dict:
        """添加实体"""
        response = requests.post(
            f'{self.base_url}/entities',
            json={
                'name': name,
                'type': entity_type,
                'attributes': attributes or {}
            }
        )
        return response.json()
    
    def add_relation(self, subject_id: str, object_id: str, relation_type: str) -> Dict:
        """添加关系"""
        response = requests.post(
            f'{self.base_url}/relations',
            json={
                'subject_id': subject_id,
                'object_id': object_id,
                'relation_type': relation_type
            }
        )
        return response.json()
    
    def get_entities(self, entity_type: str = None) -> List[Dict]:
        """获取实体"""
        params = {'type': entity_type} if entity_type else {}
        response = requests.get(f'{self.base_url}/entities', params=params)
        return response.json()

if __name__ == '__main__':
    app = MyApp()
    
    # 你的应用逻辑
    entity = app.add_entity('测试实体', 'Project', {'status': 'active'})
    print(f"创建实体: {entity['name']}")
```

---

## 🔧 开发技巧

### 1. 错误处理

```python
def safe_add_entity(name, entity_type, attributes=None):
    try:
        entity = app.add_entity(name, entity_type, attributes)
        print(f"✅ 创建成功: {name}")
        return entity
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP 错误: {e}")
        return None
    except Exception as e:
        print(f"❌ 错误: {e}")
        return None
```

### 2. 批量操作

```python
def batch_create(entities_data):
    created = []
    for data in entities_data:
        entity = app.add_entity(
            data['name'],
            data['type'],
            data.get('attributes', {})
        )
        created.append(entity)
    return created
```

### 3. 数据验证

```python
def validate_entity_type(entity_type):
    valid_types = [
        'Person', 'Organization', 'Project', 
        'Technology', 'File', 'Concept', 'Task', 'Event'
    ]
    return entity_type in valid_types
```

### 4. 关系管理

```python
def create_project_team(project_id, members):
    """为项目添加团队成员"""
    for member in members:
        member_entity = app.add_entity(
            member['name'],
            'Person',
            {'role': member['role']}
        )
        
        app.add_relation(
            member_entity['id'],
            project_id,
            'WORKS_ON'
        )
```

---

## 📚 应用场景示例

### 场景 1: 文档管理系统

```python
class DocumentManager:
    def __init__(self, client):
        self.client = client
    
    def add_document(self, title, category, tags):
        doc = self.client.add_entity(
            title,
            'File',
            {
                'category': category,
                'tags': tags,
                'created_at': datetime.now().isoformat()
            }
        )
        return doc
    
    def link_to_project(self, doc_id, project_id):
        self.client.add_relation(
            doc_id,
            project_id,
            'RELATED_TO'
        )
```

### 场景 2: 技能树系统

```python
class SkillTree:
    def __init__(self, client):
        self.client = client
    
    def add_skill(self, name, level, prerequisites):
        skill = self.client.add_entity(
            name,
            'Concept',
            {'level': level}
        )
        
        # 添加前置技能依赖
        for prereq_id in prerequisites:
            self.client.add_relation(
                skill['id'],
                prereq_id,
                'DEPENDS_ON'
            )
        
        return skill
```

### 场景 3: 组织架构管理

```python
class OrgChart:
    def __init__(self, client):
        self.client = client
    
    def add_department(self, name, parent_id=None):
        dept = self.client.add_entity(
            name,
            'Organization',
            {'type': 'department'}
        )
        
        if parent_id:
            self.client.add_relation(
                dept['id'],
                parent_id,
                'BELONGS_TO'
            )
        
        return dept
    
    def add_employee(self, name, dept_id, role):
        emp = self.client.add_entity(
            name,
            'Person',
            {'role': role}
        )
        
        self.client.add_relation(
            emp['id'],
            dept_id,
            'WORKS_FOR'
        )
        
        return emp
```

---

## 🎨 UI 开发

### HTML + JavaScript 示例

参考 `web_dashboard.html`，你可以创建自己的 Web 界面：

```html
<!DOCTYPE html>
<html>
<head>
    <title>我的应用</title>
</head>
<body>
    <h1>我的知识图谱应用</h1>
    
    <script>
        const API_URL = 'http://localhost:8000';
        
        async function addEntity(name, type) {
            const response = await fetch(`${API_URL}/entities`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name, type, attributes: {}})
            });
            return response.json();
        }
        
        // 使用
        addEntity('测试', 'Project').then(entity => {
            console.log('创建成功:', entity);
        });
    </script>
</body>
</html>
```

---

## 🚀 部署建议

### 1. 开发环境

```bash
# 使用虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install requests
```

### 2. 配置管理

```python
# config.py
class Config:
    API_URL = 'http://localhost:8000'
    TIMEOUT = 5
    RETRY_TIMES = 3

# 使用
from config import Config
client = AIOSClient(Config.API_URL)
```

### 3. 日志记录

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info('应用启动')
```

---

## 📖 更多资源

- **完整使用指南.md** - 详细的使用教程
- **快速参考.md** - API 速查表
- **KNOWLEDGE_GRAPH_GUIDE.md** - 知识图谱详细指南
- **API 文档** - http://localhost:8000/docs

---

## 💬 获取帮助

如果遇到问题：

1. 查看示例代码
2. 阅读 API 文档
3. 检查服务是否运行
4. 查看浏览器控制台错误

---

**开始开发你的第一个应用吧！** 🎉
