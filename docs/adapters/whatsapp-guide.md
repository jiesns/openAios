# 📱 WhatsApp 适配器使用指南

AIOS v2 WhatsApp 适配器通过 WhatsApp Business API 实现与 WhatsApp 的集成。

---

## ✨ 功能特性

- ✅ 文本消息收发
- ✅ 媒体消息（图片、文档、音频、视频）
- ✅ 模板消息
- ✅ Webhook 接收消息
- ✅ 电话号码白名单
- ✅ 消息状态追踪

---

## 🚀 快速开始

### 1. 前置要求

**WhatsApp Business API 账号**:
- 需要 Facebook Business Manager 账号
- 需要 WhatsApp Business API 访问权限
- 需要验证的电话号码

**获取凭证**:
1. 访问 [Facebook Developers](https://developers.facebook.com/)
2. 创建应用并添加 WhatsApp 产品
3. 获取以下信息：
   - Phone Number ID（电话号码 ID）
   - Access Token（访问令牌）
   - Verify Token（验证令牌，自定义）

### 2. 安装依赖

```bash
pip install aiohttp fastapi uvicorn
```

### 3. 基础配置

```python
from aios.adapters import WhatsAppAdapter

# 创建适配器
adapter = WhatsAppAdapter(
    phone_number_id="YOUR_PHONE_NUMBER_ID",
    access_token="YOUR_ACCESS_TOKEN",
    verify_token="YOUR_VERIFY_TOKEN",
    agent_callback=handle_message,
    webhook_url="https://your-domain.com/webhook"
)

# 启动适配器
await adapter.start()
```

---

## 📝 配置说明

### 基础配置

```yaml
# config/adapters.yaml
whatsapp:
  enabled: true
  phone_number_id: "YOUR_PHONE_NUMBER_ID"
  access_token: "YOUR_ACCESS_TOKEN"
  verify_token: "YOUR_VERIFY_TOKEN"
  webhook_url: "https://your-domain.com/webhook"
  api_version: "v18.0"
```

### 白名单配置

```yaml
whatsapp:
  allowed_numbers:
    - "+8613800138000"
    - "+8613900139000"
```

---

## 💬 发送消息

### 文本消息

```python
# 发送文本消息
success = await adapter.send_message(
    user_id="+8613800138000",
    content="你好！这是来自 AIOS 的消息。"
)
```

### 图片消息

```python
# 发送图片
success = await adapter.send_image(
    user_id="+8613800138000",
    image_path="path/to/image.jpg",
    caption="这是一张图片"
)
```

### 文档消息

```python
# 发送文档
success = await adapter.send_document(
    user_id="+8613800138000",
    document_path="path/to/document.pdf",
    caption="这是一个文档"
)
```

### 模板消息

```python
# 发送模板消息
success = await adapter.send_template_message(
    user_id="+8613800138000",
    template_name="hello_world",
    language_code="zh_CN",
    components=[
        {
            "type": "body",
            "parameters": [
                {"type": "text", "text": "张三"}
            ]
        }
    ]
)
```

---

## 📥 接收消息

### Webhook 配置

**1. 设置 Webhook URL**

在 Facebook Developers 控制台：
1. 进入 WhatsApp > Configuration
2. 设置 Webhook URL: `https://your-domain.com/webhook`
3. 设置 Verify Token（与配置中的一致）
4. 订阅消息事件

**2. 验证 Webhook**

适配器会自动处理 Webhook 验证：
```
GET /webhook?hub.mode=subscribe&hub.verify_token=YOUR_TOKEN&hub.challenge=CHALLENGE
```

**3. 接收消息**

适配器会自动处理接收到的消息：
```python
async def handle_message(message: AdapterMessage):
    """处理接收到的消息"""
    print(f"收到消息: {message.user_id} - {message.content}")
    
    # 处理消息...
    response = await process_message(message.content)
    
    # 回复消息
    await adapter.send_message(message.user_id, response)
```

---

## 🔐 安全配置

### 电话号码白名单

```python
adapter = WhatsAppAdapter(
    phone_number_id="YOUR_PHONE_NUMBER_ID",
    access_token="YOUR_ACCESS_TOKEN",
    verify_token="YOUR_VERIFY_TOKEN",
    agent_callback=handle_message,
    allowed_numbers=[
        "+8613800138000",
        "+8613900139000"
    ]
)
```

### Webhook 验证

```python
# Verify Token 用于验证 Webhook 请求
adapter = WhatsAppAdapter(
    verify_token="your_secret_verify_token",
    # ...
)
```

---

## 📊 完整示例

### 基础聊天机器人

```python
import asyncio
from aios.adapters import WhatsAppAdapter, AdapterMessage

async def handle_message(message: AdapterMessage):
    """处理消息"""
    print(f"收到消息: {message.user_id} - {message.content}")
    
    # 简单的回复逻辑
    if message.content.lower() == "你好":
        response = "你好！我是 AIOS 助手，有什么可以帮助你的吗？"
    elif message.content.lower() == "帮助":
        response = """
可用命令：
- 你好 - 打招呼
- 帮助 - 显示此帮助
- 状态 - 查看系统状态
"""
    else:
        response = f"你说：{message.content}"
    
    # 发送回复
    await adapter.send_message(message.user_id, response)

# 创建适配器
adapter = WhatsAppAdapter(
    phone_number_id="YOUR_PHONE_NUMBER_ID",
    access_token="YOUR_ACCESS_TOKEN",
    verify_token="YOUR_VERIFY_TOKEN",
    agent_callback=handle_message,
    webhook_url="https://your-domain.com/webhook"
)

# 启动
async def main():
    await adapter.start()
    
    # 保持运行
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await adapter.stop()

if __name__ == "__main__":
    asyncio.run(main())
```

### 集成 LLM

```python
from aios.adapters import WhatsAppAdapter, AdapterMessage
from aios.llm import LLMClient

# 创建 LLM 客户端
llm = LLMClient(
    provider="openai",
    model="gpt-4",
    api_key="YOUR_API_KEY"
)

async def handle_message(message: AdapterMessage):
    """使用 LLM 处理消息"""
    # 调用 LLM
    response = await llm.chat(
        messages=[
            {"role": "user", "content": message.content}
        ]
    )
    
    # 发送回复
    await adapter.send_message(
        message.user_id,
        response["content"]
    )

# 创建适配器
adapter = WhatsAppAdapter(
    phone_number_id="YOUR_PHONE_NUMBER_ID",
    access_token="YOUR_ACCESS_TOKEN",
    verify_token="YOUR_VERIFY_TOKEN",
    agent_callback=handle_message
)
```

---

## 🌐 部署 Webhook

### 使用 ngrok（开发环境）

```bash
# 安装 ngrok
# 访问 https://ngrok.com/

# 启动 ngrok
ngrok http 8080

# 使用 ngrok 提供的 URL 作为 webhook_url
# 例如: https://abc123.ngrok.io/webhook
```

### 使用云服务器（生产环境）

**1. 配置 HTTPS**

WhatsApp 要求 Webhook 必须使用 HTTPS：
```bash
# 使用 Let's Encrypt
sudo certbot --nginx -d your-domain.com
```

**2. 配置 Nginx**

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    location /webhook {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**3. 启动应用**

```bash
python whatsapp_bot.py
```

---

## 🐛 故障排除

### Webhook 验证失败

**问题**: Webhook 验证失败

**解决方案**:
1. 检查 Verify Token 是否正确
2. 确认 Webhook URL 可访问
3. 检查 HTTPS 证书是否有效
4. 查看日志：`logs/whatsapp.log`

### 消息发送失败

**问题**: 消息发送失败

**解决方案**:
1. 检查 Access Token 是否有效
2. 确认 Phone Number ID 正确
3. 检查电话号码格式（需要包含国家代码）
4. 查看 API 错误响应

### 无法接收消息

**问题**: 无法接收消息

**解决方案**:
1. 确认 Webhook 已正确配置
2. 检查是否订阅了消息事件
3. 确认电话号码在白名单中
4. 查看 Webhook 日志

---

## 📚 API 参考

### WhatsAppAdapter

```python
class WhatsAppAdapter(BaseAdapter, FileTransferMixin):
    def __init__(
        self,
        phone_number_id: str,
        access_token: str,
        verify_token: str,
        agent_callback: Callable,
        webhook_url: Optional[str] = None,
        allowed_numbers: Optional[List[str]] = None,
        **kwargs
    )
```

**参数**:
- `phone_number_id`: WhatsApp Business 电话号码 ID
- `access_token`: Facebook Graph API 访问令牌
- `verify_token`: Webhook 验证令牌
- `agent_callback`: 消息处理回调函数
- `webhook_url`: Webhook URL（可选）
- `allowed_numbers`: 允许的电话号码列表（可选）

**方法**:
- `start()`: 启动适配器
- `stop()`: 停止适配器
- `send_message(user_id, content)`: 发送文本消息
- `send_image(user_id, image_path, caption)`: 发送图片
- `send_document(user_id, document_path, caption)`: 发送文档
- `send_template_message(user_id, template_name, ...)`: 发送模板消息

---

## 💡 最佳实践

### 1. 使用模板消息

对于常见的消息类型，使用模板消息可以提高送达率：
```python
# 创建模板（在 Facebook 控制台）
# 然后使用模板发送
await adapter.send_template_message(
    user_id=user_id,
    template_name="order_confirmation",
    language_code="zh_CN"
)
```

### 2. 处理媒体文件

发送媒体文件前先上传：
```python
# 自动上传并发送
await adapter.send_image(
    user_id=user_id,
    image_path="image.jpg",
    caption="图片说明"
)
```

### 3. 错误处理

```python
try:
    success = await adapter.send_message(user_id, content)
    if not success:
        logger.error(f"发送消息失败: {user_id}")
except Exception as e:
    logger.error(f"发送消息异常: {e}")
```

### 4. 白名单管理

在生产环境中使用白名单：
```python
adapter = WhatsAppAdapter(
    allowed_numbers=["+8613800138000"],
    # ...
)
```

---

## 🔗 相关资源

- [WhatsApp Business API 文档](https://developers.facebook.com/docs/whatsapp)
- [Facebook Graph API 文档](https://developers.facebook.com/docs/graph-api)
- [AIOS v2 文档](../README.md)

---

**更新时间**: 2026-03-03  
**版本**: 1.0.0
