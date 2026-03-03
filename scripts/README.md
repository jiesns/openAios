# AIOS v2 实用脚本

这个目录包含了一些实用的开发和运维脚本。

## 📋 脚本列表

### 1. dev_setup.py - 开发环境设置

快速设置开发环境，包括依赖安装、配置初始化等。

**使用方法**:
```bash
python scripts/dev_setup.py
```

**功能**:
- ✅ 检查 Python 版本
- ✅ 安装项目依赖
- ✅ 创建配置文件
- ✅ 创建必要的目录
- ✅ 运行测试验证

---

### 2. check_health.py - 健康检查

检查系统的健康状态，包括配置、依赖、服务等。

**使用方法**:
```bash
python scripts/check_health.py
```

**检查项**:
- ✅ Python 版本
- ✅ 依赖包
- ✅ AIOS 模块
- ✅ 配置文件
- ✅ 目录结构

---

### 3. quick_start.py - 快速启动

一键启动 AIOS v2 系统，自动处理配置和初始化。

**使用方法**:
```bash
python scripts/quick_start.py
```

**功能**:
- ✅ 检查配置文件
- ✅ 加载配置
- ✅ 设置日志
- ✅ 启动 Gateway
- ✅ 保持运行

**停止**: 按 `Ctrl+C`

---

### 4. benchmark.py - 性能基准测试

测试系统各组件的性能。

**使用方法**:
```bash
python scripts/benchmark.py
```

**测试项**:
- ⚡ 事件循环性能
- ⚡ 记忆搜索性能
- ⚡ 技能执行性能

---

## 🚀 快速开始

### 首次使用

1. 设置开发环境:
```bash
python scripts/dev_setup.py
```

2. 编辑配置文件:
```bash
# 编辑 config.yaml 添加 API 密钥
nano config.yaml
```

3. 健康检查:
```bash
python scripts/check_health.py
```

4. 快速启动:
```bash
python scripts/quick_start.py
```

### 日常使用

**启动系统**:
```bash
python scripts/quick_start.py
```

**健康检查**:
```bash
python scripts/check_health.py
```

**性能测试**:
```bash
python scripts/benchmark.py
```

---

## 📝 注意事项

### 权限

某些脚本可能需要执行权限:
```bash
chmod +x scripts/*.py
```

### 依赖

确保已安装所有依赖:
```bash
pip install -e .
```

### 配置

确保 `config.yaml` 存在并配置正确:
```bash
cp config.example.yaml config.yaml
# 编辑 config.yaml
```

---

## 🔧 自定义脚本

你可以基于这些脚本创建自己的工具。

### 示例: 自动部署脚本

```python
#!/usr/bin/env python3
"""自动部署脚本"""

import subprocess

def deploy():
    # 拉取最新代码
    subprocess.run(["git", "pull"])
    
    # 安装依赖
    subprocess.run(["pip", "install", "-e", "."])
    
    # 运行测试
    subprocess.run(["python", "run_all_tests.py"])
    
    # 重启服务
    subprocess.run(["systemctl", "restart", "aios"])

if __name__ == "__main__":
    deploy()
```

---

## 📚 相关文档

- [用户指南](../docs/user-guide.md)
- [开发者指南](../docs/developer-guide.md)
- [测试指南](../TESTING.md)
- [FAQ](../docs/FAQ.md)

---

## 🆘 获取帮助

如果遇到问题:

1. 查看 [FAQ](../docs/FAQ.md)
2. 运行健康检查: `python scripts/check_health.py`
3. 查看日志: `logs/aios.log`
4. 提交 Issue

---

**最后更新**: 2026-02-12  
**维护者**: AIOS Team
