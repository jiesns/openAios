# DM 配对安全系统

## 简介

DM 配对安全系统是 AIOS v2 的访问控制模块，提供基于配对码的用户认证机制，防止陌生用户滥用代理。

## 核心特性

- 🔐 **配对码认证**: 6 位安全配对码，排除易混淆字符
- 📋 **白名单管理**: 自动管理已批准用户
- 🎯 **多种策略**: pairing、open、closed 三种访问模式
- 🔄 **通道隔离**: 每个通道独立管理
- 💾 **持久化存储**: JSON 文件自动保存
- 📝 **审计日志**: 完整记录所有操作
- 🌍 **多语言**: 支持中文和英文

## 快速开始

```python
from pathlib import Path
from aios.pairing import PairingSystem, PairingMiddleware

# 初始化
pairing_system = PairingSystem(
    storage_path=Path("data/pairing"),
    default_policy="pairing",
    code_expiry_hours=24
)
await pairing_system.initialize()

# 创建中间件
middleware = PairingMiddleware(pairing_system)

# 处理消息
allowed = await middleware.process_message(
    user_id="user123",
    channel="telegram",
    message_text="Hello",
    send_message_callback=send_message
)
```

## 模块结构

```
pairing/
├── __init__.py           # 模块导出
├── system.py             # 配对系统核心
├── middleware.py         # 配对中间件
├── models.py             # 数据模型
├── code_generator.py     # 配对码生成器
├── whitelist.py          # 白名单管理器
├── request_store.py      # 配对请求存储
├── templates.py          # 消息模板
└── README.md             # 本文件
```

## 工作流程

### 1. 陌生用户首次访问

```
用户发送消息 → 检查白名单 → 不在白名单
                    ↓
              生成配对码 (ABC123)
                    ↓
              发送配对码给用户
                    ↓
              阻止消息传递
```

### 2. 管理员批准

```
管理员批准 (ABC123) → 添加到白名单
                          ↓
                    删除配对请求
                          ↓
                    发送批准通知
```

### 3. 已批准用户访问

```
用户发送消息 → 检查白名单 → 在白名单
                    ↓
              允许消息通过
                    ↓
              传递给代理处理
```

## 配对策略

### Pairing 模式（默认）

需要配对批准：
- 陌生用户收到配对码
- 等待管理员批准
- 批准后加入白名单

### Open 模式

开放访问：
- 所有用户直接通过
- 无需配对

### Closed 模式

关闭访问：
- 只允许白名单用户
- 陌生用户收到拒绝消息

## API 概览

### PairingSystem

```python
# 检查访问权限
has_access, code = await system.check_access(user_id, channel)

# 创建配对请求
code = await system.create_pairing_request(user_id, channel)

# 批准配对
success = await system.approve_pairing(code)

# 拒绝配对
success = await system.reject_pairing(code)

# 列出待审批请求
pending = await system.list_pending_requests(channel)

# 从白名单移除
success = await system.remove_from_whitelist(user_id, channel)

# 策略管理
policy = system.get_policy(channel)
system.set_policy(channel, "open")

# 清理过期请求
cleaned = await system.cleanup_expired_requests()
```

### PairingMiddleware

```python
# 处理消息
allowed = await middleware.process_message(
    user_id, channel, message_text, send_callback
)

# 发送通知
await middleware.send_approval_notification(user_id, send_callback)
await middleware.send_rejection_notification(user_id, send_callback)
```

## 数据存储

### 白名单 (whitelist.json)

```json
{
  "telegram": ["user1", "user2"],
  "discord": ["user3"]
}
```

### 配对请求 (pairing_requests.json)

```json
{
  "ABC123": {
    "user_id": "user1",
    "channel": "telegram",
    "created_at": "2026-02-28T10:30:00",
    "metadata": {}
  }
}
```

### 策略配置 (policies.json)

```json
{
  "telegram": "pairing",
  "discord": "open"
}
```

## 测试

运行测试：

```bash
pytest tests/test_pairing_system.py -v
```

测试覆盖：
- ✅ 配对码生成器（3 个测试）
- ✅ 白名单管理器（5 个测试）
- ✅ 配对请求存储（6 个测试）
- ✅ 消息模板（3 个测试）
- ✅ 配对系统（7 个测试）

总计：24 个测试，100% 通过

## 示例

查看完整示例：

```bash
python examples/pairing_example.py
```

## 文档

详细文档请参考：
- [配对安全文档](../../../docs/pairing-security.md)
- [配置示例](../../../config/pairing.example.yaml)

## 许可证

MIT License
