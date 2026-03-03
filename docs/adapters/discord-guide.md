# Discord 适配器配置指南

## 🎮 概述

Discord 适配器允许 AIOS 通过 Discord Bot 与用户交互。支持服务器、频道、斜杠命令和嵌入消息。

## 🚀 快速开始

### 1. 创建 Discord Bot

1. 访问 [Discord Developer Portal](https://discord.com/developers/applications)
2. 点击 "New Application"
3. 输入应用名称并创建
4. 在左侧菜单选择 "Bot"
5. 点击 "Add Bot"
6. 复制 Bot Token
7. 启用以下 Privileged Gateway Intents：
   - MESSAGE CONTENT INTENT
   - SERVER MEMBERS INTENT

### 2. 邀请 Bot 到服务器

1. 在左侧菜单选择 "OAuth2" → "URL Generator"
2. 选择 Scopes：
   - `bot`
   - `applications.commands`
3. 选择 Bot Permissions：
   - Send Messages
   - Read Message History
   - Use Slash Commands
4. 复制生成的 URL 并在浏览器中打开
5. 选择服务器并授权

### 3. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  discord:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
    application_id: "YOUR_APPLICATION_ID"  # 可选
    allowed_guilds:  # 可选：限制允许的服务器
      - "123456789012345678"
    allowed_roles:  # 可选：限制允许的角色
      - "987654321098765432"
```

### 4. 启动 AIOS

```bash
aios start
```

## 📋 配置选项

### 必需配置

| 参数 | 类型 | 说明 |
|------|------|------|
| `bot_token` | string | Discord Bot Token |

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `application_id` | string | `null` | Discord Application ID（用于斜杠命令） |
| `allowed_guilds` | list | `[]` | 允许的服务器 ID 列表 |
| `allowed_roles` | list | `[]` | 允许的角色 ID 列表 |

## 🎯 使用方法

### 文本命令

在任何频道中使用命令前缀 `!`：

```
!chat 你好，AIOS！
!help
!reset
```

### 斜杠命令

使用 Discord 的斜杠命令：

```
/chat 你好，AIOS！
/help
/reset
```

### 直接消息

在频道中 @Bot 发送消息：

```
@AIOS 帮我写一段代码
```

## 🔒 权限控制

### 服务器白名单

限制只在特定服务器中工作：

```yaml
discord:
  bot_token: "YOUR_TOKEN"
  allowed_guilds:
    - "123456789012345678"  # 服务器 A
    - "876543210987654321"  # 服务器 B
```

如何获取服务器 ID：
1. 在 Discord 中启用开发者模式：
   - 用户设置 → 高级 → 开发者模式
2. 右键点击服务器图标
3. 选择 "复制 ID"

### 角色白名单

限制只有特定角色可以使用：

```yaml
discord:
  bot_token: "YOUR_TOKEN"
  allowed_roles:
    - "987654321098765432"  # 管理员角色
    - "123456789012345678"  # VIP 角色
```

如何获取角色 ID：
1. 在服务器设置中找到角色
2. 右键点击角色
3. 选择 "复制 ID"

## 🛠️ 高级配置

### 完整配置示例

```yaml
adapters:
  discord:
    enabled: true
    bot_token: "YOUR_DISCORD_BOT_TOKEN_HERE"
    application_id: "YOUR_APPLICATION_ID_HERE"
    
    # 权限控制
    allowed_guilds:
      - "YOUR_GUILD_ID_HERE"
    allowed_roles:
      - "YOUR_ROLE_ID_HERE"
    
    # 命令前缀
    command_prefix: "!"
    
    # 状态设置
    status:
      type: "playing"  # playing, streaming, listening, watching
      text: "与 AIOS 对话"
```

## 🎨 高级功能

### 嵌入消息（Embeds）

发送富文本嵌入消息：

```python
import discord

embed = discord.Embed(
    title="AIOS 响应",
    description="这是一个嵌入消息",
    color=discord.Color.blue()
)
embed.add_field(name="字段 1", value="值 1", inline=False)
embed.add_field(name="字段 2", value="值 2", inline=False)

await adapter.send_message(
    user_id="123456789012345678",
    content="",
    embed=embed
)
```

### 按钮和选择菜单

添加交互式组件：

```python
from discord.ui import Button, View

class MyView(View):
    @discord.ui.button(label="点击我", style=discord.ButtonStyle.primary)
    async def button_callback(self, interaction, button):
        await interaction.response.send_message("按钮被点击了！")

view = MyView()
await adapter.send_message(
    user_id="123456789012345678",
    content="请点击按钮：",
    view=view
)
```

## 🐛 故障排查

### Bot 离线

**问题**：Bot 在服务器中显示离线

**解决方案**：
1. 检查 Bot Token 是否正确
2. 确认 AIOS 正在运行
3. 检查网络连接
4. 查看日志中的错误信息

### 无法读取消息

**问题**：Bot 无法响应用户消息

**解决方案**：
1. 确认启用了 MESSAGE CONTENT INTENT：
   - Discord Developer Portal → Bot → Privileged Gateway Intents
   - 启用 "MESSAGE CONTENT INTENT"
2. 重启 AIOS

### 斜杠命令不显示

**问题**：输入 `/` 时看不到 Bot 的命令

**解决方案**：
1. 确认 Bot 有 `applications.commands` 权限
2. 等待几分钟（Discord 需要时间同步命令）
3. 重新邀请 Bot 到服务器

### 权限错误

**问题**：Bot 提示权限不足

**解决方案**：
1. 检查 Bot 在服务器中的角色权限
2. 确保 Bot 的角色在其他角色之上
3. 检查频道的权限覆盖设置

## 📚 API 参考

### 发送消息到频道

```python
await adapter.send_message(
    user_id="USER_ID",
    content="Hello!",
    channel_id="CHANNEL_ID"
)
```

### 发送私信

```python
await adapter.send_message(
    user_id="USER_ID",
    content="这是一条私信"
)
```

### 发送文件

```python
import discord

file = discord.File("path/to/file.txt")
await adapter.send_message(
    user_id="USER_ID",
    content="这是一个文件",
    file=file
)
```

## 🔗 相关资源

- [Discord Developer Portal](https://discord.com/developers/applications)
- [Discord.py 文档](https://discordpy.readthedocs.io/)
- [Discord API 文档](https://discord.com/developers/docs/intro)

## 💡 最佳实践

1. **安全性**
   - 保护好 Bot Token
   - 使用角色权限控制访问
   - 定期审查 Bot 权限

2. **性能**
   - 使用服务器白名单
   - 合理使用缓存
   - 避免频繁的 API 调用

3. **用户体验**
   - 使用嵌入消息美化输出
   - 提供清晰的命令帮助
   - 使用"正在输入"状态

4. **命令设计**
   - 命令名称简短明了
   - 提供命令别名
   - 使用斜杠命令提高可发现性

## 📝 示例代码

完整示例请参见：[examples/adapters_example.py](../../examples/adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0
