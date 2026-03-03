# Slack 适配器配置指南

## 💼 概述

Slack 适配器允许 AIOS 通过 Slack Bot 与企业用户交互。支持工作区、频道、斜杠命令和线程回复。

## 🚀 快速开始

### 1. 创建 Slack App

1. 访问 [Slack API](https://api.slack.com/apps)
2. 点击 "Create New App"
3. 选择 "From scratch"
4. 输入 App 名称并选择工作区
5. 创建后进入 App 设置页面

### 2. 配置 Bot Token

1. 在左侧菜单选择 "OAuth & Permissions"
2. 在 "Scopes" 部分添加以下 Bot Token Scopes：
   - `chat:write` - 发送消息
   - `chat:write.public` - 发送到公共频道
   - `channels:history` - 读取频道消息
   - `groups:history` - 读取私有频道消息
   - `im:history` - 读取私信
   - `mpim:history` - 读取群组私信
3. 点击 "Install to Workspace"
4. 复制 "Bot User OAuth Token"（以 `xoxb-` 开头）

### 3. 启用 Socket Mode

1. 在左侧菜单选择 "Socket Mode"
2. 启用 Socket Mode
3. 生成 App-Level Token：
   - 点击 "Generate Token and Scopes"
   - 添加 `connections:write` scope
   - 复制 Token（以 `xapp-` 开头）

### 4. 配置事件订阅

1. 在左侧菜单选择 "Event Subscriptions"
2. 启用 Events
3. 在 "Subscribe to bot events" 添加：
   - `app_mention` - @提及
   - `message.im` - 私信
   - `message.channels` - 频道消息（可选）

### 5. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  slack:
    enabled: true
    bot_token: "xoxb-YOUR-BOT-TOKEN"
    app_token: "xapp-YOUR-APP-TOKEN"
    allowed_workspaces:  # 可选
      - "T01234567"
    allowed_channels:  # 可选
      - "C01234567"
```

### 6. 启动 AIOS

```bash
aios start
```

## 📋 配置选项

### 必需配置

| 参数 | 类型 | 说明 |
|------|------|------|
| `bot_token` | string | Bot User OAuth Token (xoxb-...) |
| `app_token` | string | App-Level Token (xapp-...) |

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `allowed_workspaces` | list | `[]` | 允许的工作区 ID 列表 |
| `allowed_channels` | list | `[]` | 允许的频道 ID 列表 |

## 🎯 使用方法

### 私信

1. 在 Slack 中找到你的 Bot
2. 发送私信与 AI 对话

### 频道中使用

1. 邀请 Bot 到频道：`/invite @AIOS`
2. @提及 Bot：`@AIOS 你好`
3. 或使用斜杠命令：`/aios 你好`

### 斜杠命令

配置斜杠命令：
1. 在 Slack API 页面选择 "Slash Commands"
2. 创建新命令：
   - Command: `/aios`
   - Request URL: 留空（使用 Socket Mode）
   - Short Description: "与 AIOS 对话"
3. 保存

使用命令：
```
/aios 帮我写一段代码
/aios-help 显示帮助
```

## 🔒 权限控制

### 工作区白名单

```yaml
slack:
  bot_token: "xoxb-..."
  app_token: "xapp-..."
  allowed_workspaces:
    - "T01234567"  # 工作区 A
```

获取工作区 ID：
1. 在浏览器中打开 Slack
2. URL 中的 T 开头的字符串即为工作区 ID

### 频道白名单

```yaml
slack:
  bot_token: "xoxb-..."
  app_token: "xapp-..."
  allowed_channels:
    - "C01234567"  # 频道 A
    - "C98765432"  # 频道 B
```

获取频道 ID：
1. 右键点击频道名称
2. 选择 "Copy link"
3. URL 中的 C 开头的字符串即为频道 ID

## 🛠️ 高级功能

### 线程回复

Bot 会自动在线程中回复：

```python
await adapter.send_message(
    user_id="U01234567",
    content="这是回复",
    channel_id="C01234567",
    thread_ts="1234567890.123456"  # 原消息的时间戳
)
```

### 文件传输 🆕

#### 发送图片

```python
await adapter.send_image(
    user_id="U01234567",
    image_path="path/to/image.jpg",
    caption="这是一张图片",
    channel_id="C01234567"
)
```

#### 发送文档

```python
await adapter.send_document(
    user_id="U01234567",
    document_path="path/to/document.pdf",
    caption="这是一个文档",
    channel_id="C01234567"
)
```

#### 使用 FileMessage

```python
from aios.adapters.file_transfer import FileMessage

# 创建文件消息
file_msg = FileMessage.from_path(
    "path/to/file.xlsx",
    caption="Excel 报表"
)

# 发送文件
await adapter.send_file_message(
    user_id="U01234567",
    file_message=file_msg,
    channel_id="C01234567"
)
```

#### 支持的文件类型

- **图片**: JPEG, PNG, GIF, WebP, BMP (最大 10MB)
- **文档**: PDF, Word, Excel, PowerPoint, TXT, CSV (最大 50MB)
- **音频**: MP3, WAV, OGG, M4A, AAC (最大 20MB)
- **视频**: MP4, MPEG, QuickTime, AVI, WebM (最大 100MB)

### 富文本消息

使用 Block Kit 创建富文本：

```python
blocks = [
    {
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": "*这是粗体* _这是斜体_"
        }
    },
    {
        "type": "divider"
    },
    {
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": "• 列表项 1\n• 列表项 2"
        }
    }
]

await adapter.send_message(
    user_id="U01234567",
    content="Fallback text",
    blocks=blocks
)
```

### 交互式按钮

```python
blocks = [
    {
        "type": "section",
        "text": {
            "type": "mrkdwn",
            "text": "请选择一个选项："
        }
    },
    {
        "type": "actions",
        "elements": [
            {
                "type": "button",
                "text": {"type": "plain_text", "text": "选项 1"},
                "action_id": "option_1"
            },
            {
                "type": "button",
                "text": {"type": "plain_text", "text": "选项 2"},
                "action_id": "option_2"
            }
        ]
    }
]
```

## 🐛 故障排查

### Bot 无响应

**问题**：发送消息后 Bot 没有回复

**解决方案**：
1. 检查 Bot Token 和 App Token 是否正确
2. 确认 Socket Mode 已启用
3. 检查事件订阅配置
4. 查看 AIOS 日志

### 权限错误

**问题**：Bot 提示权限不足

**解决方案**：
1. 检查 Bot Token Scopes
2. 重新安装 App 到工作区
3. 确认 Bot 已被邀请到频道

### Socket Mode 连接失败

**问题**：无法建立 Socket Mode 连接

**解决方案**：
1. 检查网络连接
2. 确认 App Token 正确
3. 检查防火墙设置
4. 重启 AIOS

### 斜杠命令不工作

**问题**：斜杠命令无响应

**解决方案**：
1. 确认命令已在 Slack API 中配置
2. 检查 Request URL 是否留空（Socket Mode）
3. 重新安装 App

## 📚 API 参考

### 发送消息

```python
await adapter.send_message(
    user_id="U01234567",
    content="Hello from AIOS!",
    channel_id="C01234567"
)
```

### 发送文件

```python
await adapter.client.files_upload(
    channels="C01234567",
    file="path/to/file.txt",
    title="文件标题"
)
```

### 更新消息

```python
await adapter.client.chat_update(
    channel="C01234567",
    ts="1234567890.123456",
    text="更新后的内容"
)
```

## 🔗 相关资源

- [Slack API 文档](https://api.slack.com/)
- [Block Kit Builder](https://app.slack.com/block-kit-builder)
- [slack-bolt 文档](https://slack.dev/bolt-python/)

## 💡 最佳实践

1. **安全性**
   - 使用环境变量存储 Token
   - 定期轮换 Token
   - 限制 Bot 权限范围

2. **性能**
   - 使用线程回复减少通知
   - 合理使用 Block Kit
   - 避免频繁更新消息

3. **用户体验**
   - 使用富文本美化消息
   - 提供清晰的命令说明
   - 及时响应用户请求

4. **企业部署**
   - 使用工作区白名单
   - 配置审计日志
   - 实施访问控制

## 📝 示例代码

完整示例请参见：[examples/all_adapters_example.py](../../examples/all_adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0
