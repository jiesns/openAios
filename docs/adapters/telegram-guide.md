# Telegram 适配器配置指南

## 📱 概述

Telegram 适配器允许 AIOS 通过 Telegram Bot 与用户交互。支持私聊、群组聊天和命令处理。

## 🚀 快速开始

### 1. 创建 Telegram Bot

1. 在 Telegram 中找到 [@BotFather](https://t.me/botfather)
2. 发送 `/newbot` 命令
3. 按提示设置 Bot 名称和用户名
4. 保存 Bot Token（格式：`123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`）

### 2. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  telegram:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
    allowed_users:  # 可选：限制允许的用户
      - "123456789"
      - "987654321"
    allowed_groups:  # 可选：限制允许的群组
      - "-1001234567890"
```

### 3. 启动 AIOS

```bash
aios start
```

## 📋 配置选项

### 必需配置

| 参数 | 类型 | 说明 |
|------|------|------|
| `bot_token` | string | Telegram Bot Token |

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `allowed_users` | list | `[]` | 允许的用户 ID 列表（空表示所有用户） |
| `allowed_groups` | list | `[]` | 允许的群组 ID 列表（空表示所有群组） |

## 🎯 使用方法

### 私聊

1. 在 Telegram 中搜索你的 Bot
2. 点击 "Start" 或发送 `/start`
3. 直接发送消息与 AI 对话

### 群组聊天

1. 将 Bot 添加到群组
2. 给 Bot 管理员权限（可选，用于读取消息）
3. 在群组中 @你的Bot 发送消息

### 可用命令

- `/start` - 开始使用
- `/help` - 显示帮助信息
- `/reset` - 重置会话

## 🔒 权限控制

### 用户白名单

限制只有特定用户可以使用：

```yaml
telegram:
  bot_token: "YOUR_TOKEN"
  allowed_users:
    - "123456789"  # 用户 A
    - "987654321"  # 用户 B
```

如何获取用户 ID：
1. 添加 [@userinfobot](https://t.me/userinfobot) 到 Telegram
2. 发送任意消息
3. Bot 会返回你的用户 ID

### 群组白名单

限制只在特定群组中工作：

```yaml
telegram:
  bot_token: "YOUR_TOKEN"
  allowed_groups:
    - "-1001234567890"  # 群组 A
    - "-1009876543210"  # 群组 B
```

如何获取群组 ID：
1. 添加 [@getidsbot](https://t.me/getidsbot) 到群组
2. Bot 会发送群组 ID

## 🛠️ 高级配置

### 完整配置示例

```yaml
adapters:
  telegram:
    enabled: true
    bot_token: "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
    
    # 权限控制
    allowed_users:
      - "123456789"
    allowed_groups:
      - "-1001234567890"
    
    # 代理设置（可选）
    proxy:
      enabled: false
      url: "socks5://127.0.0.1:1080"
    
    # 超时设置（可选）
    timeout:
      connect: 10
      read: 30
```

## 🐛 故障排查

### Bot 无响应

**问题**：发送消息后 Bot 没有回复

**解决方案**：
1. 检查 Bot Token 是否正确
2. 确认 AIOS 正在运行：`aios status`
3. 查看日志：`tail -f logs/aios.log`
4. 确认用户/群组在白名单中（如果设置了）

### 权限错误

**问题**：Bot 提示"您没有权限使用此服务"

**解决方案**：
1. 检查 `allowed_users` 配置
2. 确认用户 ID 正确（使用 @userinfobot 获取）
3. 如果不需要限制，删除 `allowed_users` 配置

### 群组中无法使用

**问题**：在群组中 @Bot 没有响应

**解决方案**：
1. 确认 Bot 有读取消息的权限
2. 在 BotFather 中关闭 Privacy Mode：
   - 发送 `/mybots` 到 @BotFather
   - 选择你的 Bot
   - 选择 "Bot Settings" → "Group Privacy"
   - 选择 "Turn off"
3. 重新添加 Bot 到群组

### 连接超时

**问题**：Bot 启动时连接超时

**解决方案**：
1. 检查网络连接
2. 如果在中国大陆，配置代理：
```yaml
telegram:
  proxy:
    enabled: true
    url: "socks5://127.0.0.1:1080"
```

## 📚 API 参考

### 发送消息

```python
from aios.adapters import TelegramAdapter

adapter = TelegramAdapter(
    bot_token="YOUR_TOKEN",
    agent_callback=your_callback
)

await adapter.start()
await adapter.send_message(
    user_id="123456789",
    content="Hello from AIOS!"
)
```

### 发送富文本

```python
await adapter.send_message(
    user_id="123456789",
    content="*Bold* _Italic_ `Code`",
    parse_mode="Markdown"
)
```

### 发送按钮

```python
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("选项 1", callback_data="1")],
    [InlineKeyboardButton("选项 2", callback_data="2")]
])

await adapter.send_message(
    user_id="123456789",
    content="请选择：",
    reply_markup=keyboard
)
```

## 🔗 相关资源

- [Telegram Bot API 文档](https://core.telegram.org/bots/api)
- [python-telegram-bot 文档](https://docs.python-telegram-bot.org/)
- [BotFather 使用指南](https://core.telegram.org/bots#6-botfather)

## 💡 最佳实践

1. **安全性**
   - 不要在代码中硬编码 Token
   - 使用环境变量或配置文件
   - 定期更换 Token

2. **性能**
   - 使用白名单限制访问
   - 避免在群组中处理所有消息
   - 合理设置超时时间

3. **用户体验**
   - 提供清晰的命令说明
   - 及时响应用户消息
   - 使用"正在输入"状态

4. **错误处理**
   - 捕获并记录所有异常
   - 向用户提供友好的错误消息
   - 实现自动重试机制

## 📝 示例代码

完整示例请参见：[examples/adapters_example.py](../../examples/adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0
