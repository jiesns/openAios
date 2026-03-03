# 代码分析技能

## 描述

提供代码质量分析、语法检查、复杂度分析等功能。帮助开发者提升代码质量。

## 功能

- 语法检查
- 圈复杂度分析
- 代码风格检查
- 代码指标统计
- 导入依赖分析

## 参数

根据操作类型不同，参数有所不同：

### syntax 操作（语法检查）
- `operation` (str): "syntax"
- `code` (str, 可选): 代码内容
- `file_path` (str, 可选): 文件路径
- `language` (str, 可选): 编程语言，默认 "python"

### complexity 操作（复杂度分析）
- `operation` (str): "complexity"
- `code` (str, 可选): 代码内容
- `file_path` (str, 可选): 文件路径
- `language` (str, 可选): 编程语言，默认 "python"

### lint 操作（风格检查）
- `operation` (str): "lint"
- `code` (str, 可选): 代码内容
- `file_path` (str, 可选): 文件路径
- `language` (str, 可选): 编程语言，默认 "python"

### metrics 操作（指标统计）
- `operation` (str): "metrics"
- `code` (str, 可选): 代码内容
- `file_path` (str, 可选): 文件路径
- `language` (str, 可选): 编程语言，默认 "python"

### imports 操作（导入分析）
- `operation` (str): "imports"
- `code` (str, 可选): 代码内容
- `file_path` (str, 可选): 文件路径
- `language` (str, 可选): 编程语言，默认 "python"

## 返回值

根据操作类型返回不同的结果。

### syntax 返回
- `success` (bool): 是否成功
- `valid` (bool): 语法是否正确
- `error` (dict, 可选): 错误信息（包含行号、位置、消息）

### complexity 返回
- `success` (bool): 是否成功
- `functions` (list): 函数列表及其复杂度
- `average_complexity` (float): 平均复杂度
- `max_complexity` (int): 最大复杂度

### lint 返回
- `success` (bool): 是否成功
- `issues` (list): 问题列表
- `count` (int): 问题数量

### metrics 返回
- `success` (bool): 是否成功
- `lines` (dict): 行数统计
- `functions` (int): 函数数量
- `classes` (int): 类数量
- `imports` (int): 导入数量
- `complexity` (int): 总复杂度

### imports 返回
- `success` (bool): 是否成功
- `imports` (list): import 语句列表
- `from_imports` (list): from...import 语句列表
- `all_modules` (list): 所有模块名
- `count` (int): 模块数量

## 使用示例

```python
# 语法检查
result = await skill(operation="syntax", code="def hello():\n    print('hi')")

# 从文件检查
result = await skill(operation="syntax", file_path="main.py")

# 复杂度分析
result = await skill(operation="complexity", file_path="app.py")

# 代码风格检查
result = await skill(operation="lint", code=my_code)

# 代码指标统计
result = await skill(operation="metrics", file_path="utils.py")

# 导入依赖分析
result = await skill(operation="imports", file_path="__init__.py")
```

## 支持的语言

当前版本主要支持 Python，未来将扩展到：
- JavaScript/TypeScript
- Java
- Go
- Rust

## 分析指标说明

### 圈复杂度
- 1-10: 简单，易于维护
- 11-20: 中等复杂
- 21-50: 复杂，建议重构
- 50+: 非常复杂，难以维护

### 代码风格
- 行长度限制：120 字符
- 命名规范：函数小写下划线，类驼峰命名
- 参数数量：建议不超过 5 个

## 安全注意事项

- 仅分析代码结构，不执行代码
- 支持文件路径和代码字符串输入
- 大文件建议使用文件路径方式

## 版本

1.0.0

## 作者

AIOS Team
