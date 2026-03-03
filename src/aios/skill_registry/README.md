# AIOS v2 - 技能注册表系统

提供技能的搜索、安装、评分和管理功能，建立技能生态系统。

## 功能特性

- ✅ 技能注册和发布
- ✅ 技能搜索和发现
- ✅ 技能安装和卸载
- ✅ 技能评分和评论
- ✅ 技能依赖管理
- ✅ 技能更新
- ✅ 统计信息

## 快速开始

### 基本使用

```python
from aios.skill_registry import SkillManager, SkillMetadata, SkillCategory
from pathlib import Path

# 创建管理器
manager = SkillManager(
    registry_path=Path("./registry"),
    install_dir=Path("./skills")
)

# 注册技能
metadata = SkillMetadata(
    id="weather_forecast",
    name="天气预报",
    version="1.0.0",
    author="developer",
    description="获取天气预报信息",
    category=SkillCategory.UTILITY,
    tags=["weather", "forecast"],
    dependencies=["requests"]
)

skill = manager.register_skill(metadata, file_path="./weather_skill.py")

# 安装技能
manager.install_skill("weather_forecast")

# 搜索技能
from aios.skill_registry import SkillSearchQuery

query = SkillSearchQuery(
    keyword="weather",
    category=SkillCategory.UTILITY,
    min_rating=4.0
)

result = manager.search_skills(query)
print(f"找到 {result.total} 个技能")

# 评分
from aios.skill_registry import SkillRating

rating = SkillRating(
    skill_id="weather_forecast",
    user_id="user123",
    rating=5,
    comment="非常好用！"
)

manager.add_rating(rating)
```

## 核心组件

### SkillManager

统一的技能管理接口。

```python
from aios.skill_registry import SkillManager
from pathlib import Path

manager = SkillManager(
    registry_path=Path("./registry"),
    install_dir=Path("./skills")
)

# 注册技能
skill = manager.register_skill(metadata, file_path)

# 安装技能
manager.install_skill(skill_id)

# 卸载技能
manager.uninstall_skill(skill_id)

# 更新技能
manager.update_skill(skill_id, new_file_path)

# 搜索技能
result = manager.search_skills(query)

# 列出技能
skills = manager.list_skills(category=SkillCategory.UTILITY)

# 获取统计
stats = manager.get_stats()
```

### SkillRegistry

技能注册表，负责存储和搜索。

```python
from aios.skill_registry import SkillRegistry
from pathlib import Path

registry = SkillRegistry(Path("./registry"))

# 注册技能
skill = registry.register_skill(metadata, file_path)

# 搜索技能
result = registry.search_skills(query)

# 添加评分
registry.add_rating(rating)

# 获取评分
ratings = registry.get_skill_ratings(skill_id)
```

### SkillInstaller

技能安装器，负责安装和卸载。

```python
from aios.skill_registry import SkillInstaller
from pathlib import Path

installer = SkillInstaller(Path("./skills"))

# 安装技能
installer.install(skill)

# 卸载技能
installer.uninstall(skill)

# 更新技能
installer.update(skill, new_file_path)

# 验证安装
installer.verify_installation(skill)
```

## 数据模型

### SkillMetadata

技能元数据。

```python
from aios.skill_registry import SkillMetadata, SkillCategory

metadata = SkillMetadata(
    id="skill_id",                    # 唯一 ID
    name="技能名称",                   # 显示名称
    version="1.0.0",                  # 版本号
    author="作者",                     # 作者名
    description="技能描述",            # 详细描述
    category=SkillCategory.UTILITY,   # 分类
    tags=["tag1", "tag2"],           # 标签
    dependencies=["requests"],        # 依赖
    permissions=["network"],          # 权限
    repository="https://...",         # 仓库地址
    license="MIT"                     # 许可证
)
```

### SkillCategory

技能分类。

```python
from aios.skill_registry import SkillCategory

# 可用分类
SkillCategory.UTILITY          # 实用工具
SkillCategory.PRODUCTIVITY     # 生产力
SkillCategory.ENTERTAINMENT    # 娱乐
SkillCategory.DEVELOPMENT      # 开发
SkillCategory.DATA             # 数据
SkillCategory.COMMUNICATION    # 通讯
SkillCategory.OTHER            # 其他
```

### SkillRating

技能评分。

```python
from aios.skill_registry import SkillRating

rating = SkillRating(
    skill_id="skill_id",
    user_id="user_id",
    rating=5,                    # 1-5 星
    comment="评论内容"
)
```

## 搜索技能

### 基本搜索

```python
from aios.skill_registry import SkillSearchQuery

# 关键词搜索
query = SkillSearchQuery(keyword="weather")
result = manager.search_skills(query)

# 分类搜索
query = SkillSearchQuery(category=SkillCategory.UTILITY)
result = manager.search_skills(query)

# 标签搜索
query = SkillSearchQuery(tags=["weather", "forecast"])
result = manager.search_skills(query)

# 评分过滤
query = SkillSearchQuery(min_rating=4.0)
result = manager.search_skills(query)

# 作者过滤
query = SkillSearchQuery(author="developer")
result = manager.search_skills(query)
```

### 组合搜索

```python
query = SkillSearchQuery(
    keyword="weather",
    category=SkillCategory.UTILITY,
    min_rating=4.0,
    tags=["forecast"],
    limit=10,
    offset=0
)

result = manager.search_skills(query)

print(f"找到 {result.total} 个技能")
for skill in result.skills:
    print(f"- {skill.metadata.name} ({skill.metadata.rating}星)")
```

## 技能管理

### 注册技能

```python
# 创建元数据
metadata = SkillMetadata(
    id="my_skill",
    name="我的技能",
    version="1.0.0",
    author="我",
    description="这是一个示例技能",
    category=SkillCategory.UTILITY,
    tags=["example"],
    dependencies=["requests"]
)

# 注册
skill = manager.register_skill(
    metadata=metadata,
    file_path="./my_skill.py"
)
```

### 安装技能

```python
# 安装
success = manager.install_skill("my_skill")

if success:
    print("安装成功")
    
    # 验证安装
    if manager.verify_skill("my_skill"):
        print("验证通过")
```

### 卸载技能

```python
# 卸载
success = manager.uninstall_skill("my_skill")

if success:
    print("卸载成功")
```

### 更新技能

```python
# 更新
success = manager.update_skill(
    skill_id="my_skill",
    new_file_path="./my_skill_v2.py"
)

if success:
    print("更新成功")
```

## 评分系统

### 添加评分

```python
rating = SkillRating(
    skill_id="my_skill",
    user_id="user123",
    rating=5,
    comment="非常好用！"
)

manager.add_rating(rating)
```

### 查看评分

```python
# 获取所有评分
ratings = manager.get_skill_ratings("my_skill")

for rating in ratings:
    print(f"{rating.user_id}: {rating.rating}星 - {rating.comment}")

# 查看平均评分
skill = manager.get_skill("my_skill")
print(f"平均评分: {skill.metadata.rating}星")
```

## 统计信息

```python
stats = manager.get_stats()

print(f"总技能数: {stats['total_skills']}")
print(f"已安装: {stats['installed_skills']}")
print(f"总评分数: {stats['total_ratings']}")
print(f"平均评分: {stats['avg_rating']:.1f}星")
print(f"安装率: {stats['install_rate']:.1%}")

# 分类统计
for category, count in stats['categories'].items():
    print(f"{category}: {count} 个技能")
```

## 列出技能

### 列出所有技能

```python
skills = manager.list_skills()

for skill in skills:
    print(f"{skill.metadata.name} - {skill.metadata.rating}星")
```

### 按分类列出

```python
skills = manager.list_skills(category=SkillCategory.UTILITY)
```

### 只列出已安装的

```python
skills = manager.list_skills(installed_only=True)
```

## 技能文件格式

### 单文件技能

```python
# weather_skill.py

def get_weather(city: str) -> dict:
    """获取天气信息"""
    # 实现代码
    pass

# 技能元数据（可选）
__skill_metadata__ = {
    "id": "weather_forecast",
    "name": "天气预报",
    "version": "1.0.0",
    "author": "developer",
    "description": "获取天气预报信息"
}
```

### 目录技能

```
my_skill/
├── __init__.py
├── skill.py
├── utils.py
├── requirements.txt
└── README.md
```

## 依赖管理

技能可以声明依赖，安装时会自动安装：

```python
metadata = SkillMetadata(
    id="my_skill",
    name="我的技能",
    version="1.0.0",
    author="我",
    description="示例技能",
    category=SkillCategory.UTILITY,
    dependencies=[
        "requests>=2.28.0",
        "beautifulsoup4",
        "pandas"
    ]
)
```

## 权限声明

技能可以声明需要的权限：

```python
metadata = SkillMetadata(
    id="my_skill",
    name="我的技能",
    version="1.0.0",
    author="我",
    description="示例技能",
    category=SkillCategory.UTILITY,
    permissions=[
        "network",      # 网络访问
        "filesystem",   # 文件系统访问
        "database"      # 数据库访问
    ]
)
```

## 最佳实践

1. **清晰的命名**：使用描述性的技能 ID 和名称
2. **详细的描述**：提供完整的功能描述
3. **合适的标签**：添加相关标签便于搜索
4. **版本管理**：使用语义化版本号
5. **依赖声明**：明确列出所有依赖
6. **权限最小化**：只请求必需的权限
7. **文档完整**：提供使用文档和示例

## 示例

查看 `examples/skill_registry_example.py` 获取完整示例。

## 许可证

MIT License
