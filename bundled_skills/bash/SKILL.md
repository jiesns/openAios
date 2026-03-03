# Bash 命令执行技能

## 描述

执行 Bash 命令并返回结果。支持安全的命令执行和输出捕获。

## 功能

- 执行 shell 命令
- 捕获标准输出和标准错误
- 设置执行超时
- 工作目录控制

## 参数

- `command` (str, 必需): 要执行的命令
- `cwd` (str, 可选): 工作目录，默认为当前目录
- `timeout` (int, 可选): 超时时间（秒），默认 30 秒
- `capture_output` (bool, 可选): 是否捕获输出，默认 True

## 返回值

返回字典包含：
- `stdout` (str): 标准输出
- `stderr` (str): 标准错误
- `returncode` (int): 返回码
- `success` (bool): 是否成功执行

## 使用示例

```python
# 列出文件
result = await skill(command="ls -la")

# 在指定目录执行
result = await skill(command="pwd", cwd="/tmp")

# 设置超时
result = await skill(command="sleep 5", timeout=3)
```

## 安全注意事项

- 命令在受限环境中执行
- 避免执行危险命令（rm -rf, dd 等）
- 建议配合工具策略使用
- 设置合理的超时时间

## 版本

1.0.0

## 作者

AIOS Team
