# 飞书适配器配置指南

## 🚀 概述

飞书适配器允许 AIOS 通过飞书机器人与企业用户交互。支持消息卡片、富文本、事件订阅和交互式组件。

## 🎯 快速开始

### 1. 创建飞书应用

1. 访问[飞书开放平台](https://open.feishu.cn/)
2. 点击"创建企业自建应用"
3. 填写应用信息：
   - 应用名称
   - 应用描述
   - 应用图标
4. 创建成功后获取：
   - App ID
   - App Secret

### 2. 配置应用权限

在"权限管理"中添加以下权限：

**消息权限**:
- `im:message` - 获取与发送单聊、群组消息
- `im:message:send_as_bot` - 以应用身份发消息
- `im:chat` - 获取群组信息

**通讯录权限**（可选）:
- `contact:user.base:readonly` - 获取用户基本信息

### 3. 配置事件订阅

1. 在"事件订阅"中配置请求地址：
   ```
   https://your-domain.com/feishu/events
   ```

2. 添加事件：
   - `im.message.receive_v1` - 接收消息
   - `im.message.message_read_v1` - 消息已读（可选）

3. 保存配置并通过验证

### 4. 发布应用

1. 在"版本管理与发布"中创建版本
2. 提交审核
3. 审核通过后发布到企业

### 5. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  feishu:
    enabled: true
    app_id: "cli_a1234567890abcde"
    app_secret: "1234567890abcdefghijklmnopqrstuv"
    verification_token: "YOUR_VERIFICATION_TOKEN"  # 事件订阅的 Token
    encrypt_key: "YOUR_ENCRYPT_KEY"  # 可选：消息加密 Key
```

### 6. 启动 AIOS

```bash
aios start
```

## 📋 配置选项

### 必需配置

| 参数 | 类型 | 说明 |
|------|------|------|
| `app_id` | string | 飞书应用 ID |
| `app_secret` | string | 飞书应用 Secret |

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `verification_token` | string | `null` | 事件订阅验证 Token |
| `encrypt_key` | string | `null` | 消息加密 Key |
| `webhook_url` | string | `null` | Webhook 地址（群机器人） |
| `allowed_users` | list | `[]` | 允许的用户 ID 列表 |
| `allowed_chats` | list | `[]` | 允许的群聊 ID 列表 |

## 🎯 使用方法

### 私聊

1. 在飞书中搜索应用名称
2. 发送消息与 AI 对话
3. Bot 会自动回复

### 群聊

1. 在群聊中添加机器人
2. @机器人发送消息
3. 或直接发送消息（如果配置了）

### 斜杠命令

在消息框中输入 `/` 可以看到应用的命令。

## 🔒 权限控制

### 用户白名单

```yaml
feishu:
  app_id: "cli_..."
  app_secret: "..."
  allowed_users:
    - "ou_1234567890abcdef"  # 用户 A
    - "ou_fedcba0987654321"  # 用户 B
```

获取用户 ID：
- 通过事件消息中的 `sender.sender_id.user_id`
- 或使用通讯录 API 查询

### 群聊白名单

```yaml
feishu:
  app_id: "cli_..."
  app_secret: "..."
  allowed_chats:
    - "oc_1234567890abcdef"  # 群聊 A
    - "oc_fedcba0987654321"  # 群聊 B
```

## 🛠️ 高级功能

### 消息卡片

发送交互式卡片消息：

```python
card = {
    "config": {
        "wide_screen_mode": True
    },
    "header": {
        "title": {
            "tag": "plain_text",
            "content": "卡片标题"
        },
        "template": "blue"
    },
    "elements": [
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": "**这是粗体** *这是斜体*"
            }
        },
        {
            "tag": "action",
            "actions": [
                {
                    "tag": "button",
                    "text": {
                        "tag": "plain_text",
                        "content": "点击按钮"
                    },
                    "type": "primary",
                    "value": {"key": "value"}
                }
            ]
        }
    ]
}

await adapter.send_message(
    user_id="ou_...",
    content="",
    msg_type="interactive",
    card=card
)
```

### 富文本消息

```python
content = {
    "zh_cn": {
        "title": "标题",
        "content": [
            [
                {"tag": "text", "text": "普通文本 "},
                {"tag": "a", "text": "链接", "href": "https://aios.ai"},
                {"tag": "at", "user_id": "ou_..."}
            ]
        ]
    }
}

await adapter.send_message(
    user_id="ou_...",
    content="",
    msg_type="post",
    post_content=content
)
```

### 图片消息

```python
# 先上传图片
image_key = await adapter.upload_image("path/to/image.jpg")

# 发送图片消息
await adapter.send_message(
    user_id="ou_...",
    content="",
    msg_type="image",
    image_key=image_key
)
```

### 文件消息

```python
# 上传文件
file_key = await adapter.upload_file("path/to/file.pdf")

# 发送文件消息
await adapter.send_message(
    user_id="ou_...",
    content="",
    msg_type="file",
    file_key=file_key
)
```

## 🐛 故障排查

### 应用无响应

**问题**：发送消息后应用没有回复

**解决方案**：
1. 检查 App ID 和 App Secret 是否正确
2. 确认应用已发布到企业
3. 检查权限配置
4. 查看 AIOS 日志

### 事件订阅失败

**问题**：事件订阅配置验证失败

**解决方案**：
1. 确认请求地址可以公网访问
2. 检查 Verification Token 是否正确
3. 确认服务器正确响应验证请求
4. 查看飞书开放平台的错误提示

### 权限不足

**问题**：提示权限不足

**解决方案**：
1. 检查应用权限配置
2. 重新发布应用版本
3. 确认用户已添加应用

### 消息发送失败

**问题**：API 返回错误

**解决方案**：
1. 检查 Access Token 是否有效
2. 确认消息格式正确
3. 查看错误码和错误信息
4. 检查频率限制

## 📚 API 参考

### 发送文本消息

```python
await adapter.send_message(
    user_id="ou_...",
    content="Hello from AIOS!",
    msg_type="text"
)
```

### 发送卡片消息

```python
await adapter.send_message(
    user_id="ou_...",
    content="",
    msg_type="interactive",
    card=card_content
)
```

### 回复消息

```python
await adapter.send_message(
    user_id="ou_...",
    content="这是回复",
    reply_message_id="om_..."  # 原消息 ID
)
```

### 更新卡片

```python
await adapter.update_card(
    message_id="om_...",
    card=updated_card
)
```

## 🔗 相关资源

- [飞书开放平台](https://open.feishu.cn/)
- [消息卡片搭建工具](https://open.feishu.cn/tool/cardbuilder)
- [API 文档](https://open.feishu.cn/document/home/index)

## 💡 最佳实践

1. **安全性**
   - 保护好 App Secret
   - 使用消息加密
   - 验证事件来源

2. **消息设计**
   - 使用卡片美化消息
   - 提供交互式按钮
   - 合理使用富文本

3. **性能优化**
   - 缓存 Access Token
   - 使用批量接口
   - 实现消息队列

4. **用户体验**
   - 及时响应消息
   - 提供清晰的指引
   - 处理各种消息类型

## 📝 完整配置示例

```yaml
adapters:
  feishu:
    enabled: true
    
    # 应用配置
    app_id: "cli_a1234567890abcde"
    app_secret: "1234567890abcdefghijklmnopqrstuv"
    
    # 事件订阅
    verification_token: "YOUR_VERIFICATION_TOKEN"
    encrypt_key: "YOUR_ENCRYPT_KEY"
    
    # 权限控制
    allowed_users:
      - "ou_1234567890abcdef"
    allowed_chats:
      - "oc_1234567890abcdef"
    
    # 服务器配置
    server:
      host: "0.0.0.0"
      port: 8080
      path: "/feishu/events"
    
    # 消息设置
    default_msg_type: "text"
    enable_card: true
    enable_rich_text: true
```

## 🎨 消息卡片示例

### 简单卡片

```json
{
  "config": {
    "wide_screen_mode": true
  },
  "header": {
    "title": {
      "tag": "plain_text",
      "content": "AIOS 响应"
    },
    "template": "blue"
  },
  "elements": [
    {
      "tag": "div",
      "text": {
        "tag": "lark_md",
        "content": "这是 AI 的回复内容"
      }
    }
  ]
}
```

### 带按钮的卡片

```json
{
  "elements": [
    {
      "tag": "div",
      "text": {
        "tag": "lark_md",
        "content": "请选择操作："
      }
    },
    {
      "tag": "action",
      "actions": [
        {
          "tag": "button",
          "text": {
            "tag": "plain_text",
            "content": "确认"
          },
          "type": "primary",
          "value": {"action": "confirm"}
        },
        {
          "tag": "button",
          "text": {
            "tag": "plain_text",
            "content": "取消"
          },
          "type": "default",
          "value": {"action": "cancel"}
        }
      ]
    }
  ]
}
```

## 📝 示例代码

完整示例请参见：[examples/all_adapters_example.py](../../examples/all_adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0
