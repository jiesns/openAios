# Git 操作技能

## 描述

提供 Git 版本控制相关操作功能。支持常用的 Git 命令，帮助管理代码版本。

## 功能

- 查看仓库状态
- 查看提交日志
- 查看文件差异
- 提交更改
- 分支管理
- 添加文件到暂存区
- 推送和拉取
- 远程仓库管理

## 参数

根据操作类型不同，参数有所不同：

### status 操作（查看状态）
- `operation` (str): "status"
- `repo_path` (str, 可选): 仓库路径，默认当前目录
- `timeout` (int, 可选): 超时时间（秒），默认 30

### log 操作（查看日志）
- `operation` (str): "log"
- `repo_path` (str, 可选): 仓库路径
- `limit` (int, 可选): 日志条数，默认 10
- `timeout` (int, 可选): 超时时间（秒），默认 30

### diff 操作（查看差异）
- `operation` (str): "diff"
- `repo_path` (str, 可选): 仓库路径
- `files` (list, 可选): 文件列表，默认所有文件
- `timeout` (int, 可选): 超时时间（秒），默认 30

### commit 操作（提交更改）
- `operation` (str): "commit"
- `repo_path` (str, 可选): 仓库路径
- `message` (str, 必需): 提交消息
- `timeout` (int, 可选): 超时时间（秒），默认 30

### branch 操作（分支管理）
- `operation` (str): "branch"
- `repo_path` (str, 可选): 仓库路径
- `branch` (str, 可选): 分支名（创建/切换），不提供则列出所有分支
- `timeout` (int, 可选): 超时时间（秒），默认 30

### add 操作（添加文件）
- `operation` (str): "add"
- `repo_path` (str, 可选): 仓库路径
- `files` (list, 可选): 文件列表，默认添加所有
- `timeout` (int, 可选): 超时时间（秒），默认 30

### push 操作（推送）
- `operation` (str): "push"
- `repo_path` (str, 可选): 仓库路径
- `timeout` (int, 可选): 超时时间（秒），默认 30

### pull 操作（拉取）
- `operation` (str): "pull"
- `repo_path` (str, 可选): 仓库路径
- `timeout` (int, 可选): 超时时间（秒），默认 30

### remote 操作（远程仓库）
- `operation` (str): "remote"
- `repo_path` (str, 可选): 仓库路径
- `timeout` (int, 可选): 超时时间（秒），默认 30

## 返回值

根据操作类型返回不同的结果。

### status 返回
- `success` (bool): 是否成功
- `files` (dict): 文件状态分类
  - `modified`: 已修改文件
  - `added`: 已添加文件
  - `deleted`: 已删除文件
  - `untracked`: 未跟踪文件
- `clean` (bool): 工作区是否干净

### log 返回
- `success` (bool): 是否成功
- `commits` (list): 提交列表
- `count` (int): 提交数量

### diff 返回
- `success` (bool): 是否成功
- `diff` (str): 差异内容
- `has_changes` (bool): 是否有变更

### branch 返回
- `success` (bool): 是否成功
- `branches` (list): 分支列表（列出操作）
- `current` (str): 当前分支（列出操作）

### remote 返回
- `success` (bool): 是否成功
- `remotes` (dict): 远程仓库字典

## 使用示例

```python
# 查看状态
result = await skill(operation="status")

# 查看日志
result = await skill(operation="log", limit=5)

# 查看差异
result = await skill(operation="diff", files=["main.py"])

# 添加文件
result = await skill(operation="add", files=["*.py"])

# 提交更改
result = await skill(operation="commit", message="Fix bug")

# 列出分支
result = await skill(operation="branch")

# 创建分支
result = await skill(operation="branch", branch="feature-x")

# 推送
result = await skill(operation="push")

# 拉取
result = await skill(operation="pull")

# 查看远程仓库
result = await skill(operation="remote")
```

## 依赖要求

需要系统安装 Git：

```bash
# Ubuntu/Debian
sudo apt-get install git

# macOS
brew install git

# Windows
# 从 https://git-scm.com 下载安装
```

## 安全注意事项

- 仅支持白名单中的 Git 操作
- 自动验证仓库路径有效性
- 超时控制防止长时间阻塞
- 不支持危险操作（如 reset --hard）
- 建议在受控环境中使用

## 版本

1.0.0

## 作者

AIOS Team
