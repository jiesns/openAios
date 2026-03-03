# DM 配对安全机制

## 概述

DM 配对安全机制是 AIOS v2 的访问控制功能，用于防止陌生用户滥用代理。当陌生用户首次向代理发送消息时，系统会生成配对码，用户需要等待管理员批准后才能与代理交互。

## 功能特性

- ✅ **配对码机制**: 自动生成 6 位配对码，有效期 24 小时
- ✅ **白名单管理**: 批准的用户自动加入白名单
- ✅ **多种策略**: 支持 pairing、open、closed 三种访问策略
- ✅ **通道隔离**: 每个通道独立管理白名单和策略
- ✅ **持久化存储**: 所有数据自动保存到 JSON 文件
- ✅ **审计日志**: 完整记录所有配对操作
- ✅ **多语言支持**: 支持中文和英文消息模板

## 快速开始

### 1. 安装

配对系统已集成在 AIOS v2 中，无需额外安装。

### 2. 初始化配对系统

```python
from pathlib import Path
from aios.pairing import PairingSystem, PairingMiddleware

# 创建配对系统
pairing_system = PairingSystem(
    storage_path=Path("data/pairing"),
    default_policy="pairing",  # 默认策略
    code_expiry_hours=24       # 配对码有效期
)

# 初始化
await pairing_system.initialize()
```

### 3. 创建中间件

```python
from aios.pairing import MessageTemplates

# 创建消息模板（可选）
templates = MessageTemplates(language="zh")

# 创建中间件
middleware = PairingMiddleware(pairing_system, templates)
```

### 4. 处理消息

```python
async def send_message(user_id: str, text: str):
    """发送消息的回调函数"""
    # 实现你的消息发送逻辑
    pass

# 检查访问权限
allowed = await middleware.process_message(
    user_id="user123",
    channel="telegram",
    message_text="你好！",
    send_message_callback=send_message
)

if allowed:
    # 消息通过，调用代理处理
    pass
else:
    # 消息被拦截，已发送配对码给用户
    pass
```

## 配对策略

### Pairing 模式（默认）

陌生用户需要配对批准才能访问：

1. 陌生用户发送消息
2. 系统生成配对码并发送给用户
3. 用户将配对码发送给管理员
4. 管理员批准后，用户加入白名单
5. 用户可以自由对话

### Open 模式

所有用户都可以直接访问，无需配对：

```python
pairing_system.set_policy("telegram", "open")
```

### Closed 模式

只允许白名单用户访问，陌生用户无法配对：

```python
pairing_system.set_policy("telegram", "closed")
```

## 管理操作

### 查看待审批请求

```python
# 查看所有待审批请求
pending = await pairing_system.list_pending_requests()

# 按通道过滤
pending = await pairing_system.list_pending_requests(channel="telegram")

for req in pending:
    print(f"配对码: {req['code']}")
    print(f"用户: {req['user_id']}")
    print(f"通道: {req['channel']}")
    print(f"创建时间: {req['created_at']}")
```

### 批准配对请求

```python
# 通过配对码批准
success = await pairing_system.approve_pairing("ABC123")

# 通过用户 ID 批准
success = await pairing_system.approve_pairing(
    "user123",
    channel="telegram"
)

# 发送批准通知
if success:
    await middleware.send_approval_notification(
        "user123",
        send_message
    )
```

### 拒绝配对请求

```python
# 通过配对码拒绝
success = await pairing_system.reject_pairing("ABC123")

# 发送拒绝通知
if success:
    await middleware.send_rejection_notification(
        "user123",
        send_message
    )
```

### 从白名单移除用户

```python
success = await pairing_system.remove_from_whitelist(
    user_id="user123",
    channel="telegram",
    operator="admin"
)
```

### 清理过期请求

```python
# 手动清理
cleaned = await pairing_system.cleanup_expired_requests()
print(f"清理了 {cleaned} 个过期请求")
```

## 自定义消息模板

### 使用自定义模板

```python
custom_templates = {
    "pairing_request": "你好！你的配对码是 {code}，请联系管理员。",
    "approval": "欢迎加入！",
    "rejection": "抱歉，你的请求被拒绝了。"
}

templates = MessageTemplates(
    language="zh",
    custom_templates=custom_templates
)
```

### 支持的模板键

- `pairing_request`: 配对请求消息（需要 `{code}` 占位符）
- `pairing_pending`: 配对等待消息（需要 `{code}` 占位符）
- `approval`: 批准消息
- `rejection`: 拒绝消息
- `closed`: 关闭模式消息

## 数据存储

配对系统使用 JSON 文件存储数据：

```
data/pairing/
├── whitelist.json          # 白名单
├── pairing_requests.json   # 配对请求
└── policies.json           # 策略配置
```

### 白名单格式

```json
{
  "telegram": ["user1", "user2"],
  "discord": ["user3"],
  "slack": ["user4"]
}
```

### 配对请求格式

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

### 策略配置格式

```json
{
  "telegram": "pairing",
  "discord": "open",
  "slack": "closed"
}
```

## 集成到适配器

### 修改适配器的 handle_message 方法

```python
from aios.pairing import PairingSystem, PairingMiddleware

class MyAdapter(BaseAdapter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # 初始化配对系统
        self.pairing_system = PairingSystem(
            storage_path=Path("data/pairing"),
            default_policy="pairing"
        )
        self.pairing_middleware = PairingMiddleware(self.pairing_system)
    
    async def handle_message(self, message):
        """处理消息"""
        # 检查访问权限
        allowed = await self.pairing_middleware.process_message(
            user_id=message.user_id,
            channel=self.name,
            message_text=message.text,
            send_message_callback=self.send_message
        )
        
        if not allowed:
            # 消息被拦截
            return
        
        # 消息通过，调用代理处理
        await self.agent.process_message(message)
```

## 最佳实践

### 1. 定期清理过期请求

使用定时任务定期清理过期的配对请求：

```python
import asyncio

async def cleanup_task(pairing_system):
    """定期清理任务"""
    while True:
        await asyncio.sleep(3600)  # 每小时执行一次
        cleaned = await pairing_system.cleanup_expired_requests()
        if cleaned > 0:
            logger.info(f"Cleaned up {cleaned} expired requests")

# 启动清理任务
asyncio.create_task(cleanup_task(pairing_system))
```

### 2. 审计日志

配对系统会自动记录所有操作到日志：

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pairing_audit.log'),
        logging.StreamHandler()
    ]
)
```

### 3. 备份数据

定期备份配对数据：

```python
import shutil
from datetime import datetime

def backup_pairing_data():
    """备份配对数据"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(f"backups/pairing_{timestamp}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    shutil.copytree("data/pairing", backup_dir)
    logger.info(f"Backed up pairing data to {backup_dir}")
```

## 故障排除

### 问题：配对码生成失败

**原因**: 可能是随机数生成器问题或重试次数不足。

**解决方案**: 检查日志，确认错误信息。配对码生成器会自动重试 3 次。

### 问题：白名单数据丢失

**原因**: 文件损坏或写入失败。

**解决方案**: 
1. 检查 `data/pairing/whitelist.json.backup` 备份文件
2. 从备份恢复数据
3. 检查文件权限

### 问题：消息发送失败

**原因**: 发送消息的回调函数抛出异常。

**解决方案**: 
1. 检查适配器的 `send_message` 方法实现
2. 配对系统会记录警告日志但不会影响配对请求的创建

## API 参考

详细的 API 文档请参考代码中的 docstring。

主要类：
- `PairingSystem`: 配对系统核心类
- `PairingMiddleware`: 配对中间件
- `MessageTemplates`: 消息模板
- `PairingRequest`: 配对请求数据模型

## 示例代码

完整的示例代码请参考：
- `examples/pairing_example.py`: 基本使用示例
- `tests/test_pairing_system.py`: 单元测试示例

## 许可证

MIT License

