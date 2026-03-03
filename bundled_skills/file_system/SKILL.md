# 文件系统操作技能

## 描述

提供安全的文件系统操作功能，包括读取、写入、列出文件等。

## 功能

- 读取文件内容
- 写入文件内容
- 列出目录内容
- 检查文件/目录是否存在
- 创建目录
- 删除文件/目录
- 获取文件信息

## 参数

根据操作类型不同，参数有所不同：

### read 操作
- `operation` (str): "read"
- `path` (str): 文件路径

### write 操作
- `operation` (str): "write"
- `path` (str): 文件路径
- `content` (str): 文件内容
- `append` (bool, 可选): 是否追加，默认 False

### list 操作
- `operation` (str): "list"
- `path` (str): 目录路径
- `recursive` (bool, 可选): 是否递归，默认 False

### exists 操作
- `operation` (str): "exists"
- `path` (str): 文件/目录路径

### mkdir 操作
- `operation` (str): "mkdir"
- `path` (str): 目录路径
- `parents` (bool, 可选): 是否创建父目录，默认 True

### delete 操作
- `operation` (str): "delete"
- `path` (str): 文件/目录路径

### info 操作
- `operation` (str): "info"
- `path` (str): 文件/目录路径

## 返回值

根据操作类型返回不同的结果。

## 使用示例

```python
# 读取文件
result = await skill(operation="read", path="config.yaml")

# 写入文件
result = await skill(operation="write", path="output.txt", content="Hello")

# 列出目录
result = await skill(operation="list", path="./src")

# 检查存在
result = await skill(operation="exists", path="file.txt")

# 创建目录
result = await skill(operation="mkdir", path="./new_dir")

# 删除文件
result = await skill(operation="delete", path="temp.txt")

# 获取文件信息
result = await skill(operation="info", path="README.md")
```

## 安全注意事项

- 路径验证，防止目录遍历攻击
- 文件大小限制
- 建议配合工具策略使用
- 敏感目录保护

## 版本

1.0.0

## 作者

AIOS Team
