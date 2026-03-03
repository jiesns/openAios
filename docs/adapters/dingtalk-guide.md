# 钉钉适配器配置指南

## 📱 概述

钉钉适配器允许 AIOS 通过钉钉群机器人与企业用户交互。支持 Webhook 消息、Markdown 格式和签名验证。

## 🚀 快速开始

### 1. 创建钉钉群机器人

1. 在钉钉中创建或打开一个群聊
2. 点击群设置 → 智能群助手 → 添加机器人
3. 选择"自定义"机器人
4. 设置机器人名称和头像
5. 选择安全设置：
   - 推荐：加签（获取 Secret）
   - 或：自定义关键词
   - 或：IP 地址
6. 复制 Webhook 地址

### 2. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  dingtalk:
    enabled: true
    webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN"
    webhook_secret: "YOUR_SECRET"  # 如果使用加签
```

### 3. 启动 AIOS

```bash
aios start
```

## 📋 配置选项

### 必需配置

| 参数 | 类型 | 说明 |
|------|------|------|
| `webhook_url` | string | 钉钉 Webhook 地址 |

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `webhook_secret` | string | `null` | 加签密钥（推荐） |
| `keywords` | list | `[]` | 自定义关键词列表 |
| `at_all` | boolean | `false` | 是否 @所有人 |
| `at_mobiles` | list | `[]` | @指定手机号列表 |

## 🎯 使用方法

### 发送消息

钉钉群机器人是单向的，只能发送消息，不能接收：

```python
await adapter.send_message(
    user_id="群ID",  # 可以是任意标识
    content="Hello from AIOS!"
)
```

### 接收消息（Outgoing 机器人）

如果需要接收消息，需要配置 Outgoing 机器人：

1. 创建 Outgoing 机器人
2. 配置 POST 地址
3. 设置 Token
4. 在 AIOS 中配置接收端点

```yaml
dingtalk:
  webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=..."
  webhook_secret: "..."
  
  # Outgoing 配置
  outgoing:
    enabled: true
    token: "YOUR_OUTGOING_TOKEN"
    port: 8080
```

## 🔒 安全设置

### 加签验证（推荐）

最安全的方式，使用密钥签名：

```yaml
dingtalk:
  webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=..."
  webhook_secret: "SEC1234567890abcdef"
```

### 自定义关键词

消息必须包含关键词才能发送：

```yaml
dingtalk:
  webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=..."
  keywords:
    - "AIOS"
    - "AI助手"
```

### IP 地址白名单

限制只能从特定 IP 发送：

1. 在钉钉机器人设置中配置 IP 白名单
2. 确保 AIOS 服务器 IP 在白名单中

## 🛠️ 高级功能

### Markdown 消息

发送格式化的 Markdown 消息：

```python
content = """
# 标题

## 子标题

**粗体** *斜体*

- 列表项 1
- 列表项 2

[链接](https://aios.ai)
"""

await adapter.send_message(
    user_id="群ID",
    content=content,
    msg_type="markdown",
    title="消息标题"
)
```

### @指定用户

```python
await adapter.send_message(
    user_id="群ID",
    content="请查看这条消息",
    at_mobiles=["13800138000", "13900139000"]
)
```

### @所有人

```python
await adapter.send_message(
    user_id="群ID",
    content="重要通知",
    at_all=True
)
```

### Link 消息

发送带链接的消息：

```python
await adapter.send_message(
    user_id="群ID",
    content="",
    msg_type="link",
    title="消息标题",
    text="消息内容",
    message_url="https://aios.ai",
    pic_url="https://aios.ai/logo.png"
)
```

### ActionCard 消息

发送带按钮的卡片消息：

```python
await adapter.send_message(
    user_id="群ID",
    content="",
    msg_type="actionCard",
    title="卡片标题",
    text="卡片内容",
    single_title="查看详情",
    single_url="https://aios.ai"
)
```

## 🐛 故障排查

### 消息发送失败

**问题**：调用 API 返回错误

**解决方案**：
1. 检查 Webhook URL 是否正确
2. 确认安全设置配置正确
3. 检查消息是否包含关键词（如果设置了）
4. 查看错误码和错误信息

### 签名验证失败

**问题**：提示签名验证失败

**解决方案**：
1. 检查 Secret 是否正确
2. 确认时间戳生成正确
3. 检查签名算法实现

### 频率限制

**问题**：提示发送频率过快

**解决方案**：
- 钉钉限制每个机器人每分钟最多 20 条消息
- 实现消息队列和限流
- 合并多条消息

### 关键词不匹配

**问题**：消息无法发送

**解决方案**：
1. 确认消息包含配置的关键词
2. 在 AIOS 配置中添加关键词
3. 或改用加签验证

## 📚 API 参考

### 发送文本消息

```python
await adapter.send_message(
    user_id="群ID",
    content="Hello from AIOS!"
)
```

### 发送 Markdown

```python
await adapter.send_message(
    user_id="群ID",
    content="# 标题\n\n内容",
    msg_type="markdown",
    title="标题"
)
```

### 发送链接

```python
await adapter.send_message(
    user_id="群ID",
    content="",
    msg_type="link",
    title="标题",
    text="内容",
    message_url="https://example.com"
)
```

## 🔗 相关资源

- [钉钉机器人文档](https://open.dingtalk.com/document/robots/custom-robot-access)
- [钉钉开放平台](https://open.dingtalk.com/)
- [消息类型说明](https://open.dingtalk.com/document/robots/custom-robot-access)

## 💡 最佳实践

1. **安全性**
   - 优先使用加签验证
   - 定期更换 Secret
   - 不要泄露 Webhook URL

2. **消息设计**
   - 使用 Markdown 美化消息
   - 合理使用 @功能
   - 避免频繁 @所有人

3. **频率控制**
   - 实现消息队列
   - 合并相似消息
   - 遵守频率限制

4. **错误处理**
   - 捕获并记录错误
   - 实现重试机制
   - 提供降级方案

## 📝 完整配置示例

```yaml
adapters:
  dingtalk:
    enabled: true
    
    # Webhook 配置
    webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=..."
    webhook_secret: "SEC1234567890abcdef"
    
    # 消息设置
    at_all: false
    at_mobiles: []
    keywords: ["AIOS"]
    
    # Outgoing 配置（可选）
    outgoing:
      enabled: false
      token: "YOUR_TOKEN"
      port: 8080
      aes_key: "YOUR_AES_KEY"
    
    # 限流设置
    rate_limit:
      enabled: true
      max_per_minute: 18  # 留有余量
```

## 📝 示例代码

完整示例请参见：[examples/all_adapters_example.py](../../examples/all_adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0
