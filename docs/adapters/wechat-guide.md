# 微信适配器配置指南

## 💬 概述

微信适配器允许 AIOS 通过微信与国内用户交互。支持私聊、群聊和文件传输。

⚠️ **注意**: 微信适配器基于 itchat 库，使用网页版微信协议。由于微信官方限制，部分账号可能无法使用网页版微信。

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install itchat
```

### 2. 配置 AIOS

在 `config/adapters.yaml` 中添加：

```yaml
adapters:
  wechat:
    enabled: true
    hot_reload: true  # 热重载（保持登录状态）
    qr_callback: "terminal"  # 二维码显示方式：terminal 或 file
    allowed_users:  # 可选：限制允许的用户
      - "好友昵称1"
      - "好友昵称2"
    allowed_groups:  # 可选：限制允许的群组
      - "群聊名称1"
```

### 3. 启动 AIOS

```bash
aios start
```

### 4. 扫码登录

1. 启动后会显示二维码
2. 使用微信扫描二维码
3. 在手机上确认登录
4. 登录成功后即可使用

## 📋 配置选项

### 必需配置

无必需配置，使用默认值即可。

### 可选配置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `hot_reload` | boolean | `true` | 是否启用热重载（保持登录） |
| `qr_callback` | string | `"terminal"` | 二维码显示方式 |
| `allowed_users` | list | `[]` | 允许的用户昵称列表 |
| `allowed_groups` | list | `[]` | 允许的群组名称列表 |
| `cache_path` | string | `"data/wechat"` | 缓存目录 |

## 🎯 使用方法

### 私聊

1. 在微信中找到登录的账号
2. 发送消息与 AI 对话
3. Bot 会自动回复

### 群聊

1. 将登录的账号拉入群聊
2. 在群里 @Bot 发送消息
3. 或直接发送消息（如果配置了群组白名单）

### 文件传输

支持接收和发送：
- 图片
- 文档
- 语音消息
- 视频

## 🔒 权限控制

### 用户白名单

限制只有特定好友可以使用：

```yaml
wechat:
  hot_reload: true
  allowed_users:
    - "张三"
    - "李四"
```

### 群组白名单

限制只在特定群组中工作：

```yaml
wechat:
  hot_reload: true
  allowed_groups:
    - "工作群"
    - "项目讨论组"
```

## 🛠️ 高级配置

### 完整配置示例

```yaml
adapters:
  wechat:
    enabled: true
    
    # 登录设置
    hot_reload: true
    qr_callback: "terminal"
    cache_path: "data/wechat"
    
    # 权限控制
    allowed_users:
      - "张三"
    allowed_groups:
      - "工作群"
    
    # 消息设置
    enable_group_at: true  # 群聊中需要 @才响应
    enable_file_transfer: true  # 启用文件传输
    
    # 自动回复设置
    auto_accept_friend: false  # 自动接受好友请求
    welcome_message: "你好！我是 AIOS AI 助手。"
```

## 🎨 高级功能

### 发送图片

```python
await adapter.send_message(
    user_id="好友昵称",
    content="",
    file_path="path/to/image.jpg"
)
```

### 发送文件

```python
await adapter.send_message(
    user_id="好友昵称",
    content="这是一个文件",
    file_path="path/to/document.pdf"
)
```

### 群聊消息

```python
await adapter.send_message(
    user_id="群聊名称",
    content="大家好！",
    is_group=True
)
```

## 🐛 故障排查

### 无法登录

**问题**：扫码后无法登录

**解决方案**：
1. 检查账号是否支持网页版微信
2. 尝试使用其他微信账号
3. 确认网络连接正常
4. 清除缓存后重试：删除 `data/wechat` 目录

### 账号被限制

**问题**：提示"当前账号无法登录网页版微信"

**解决方案**：
- 这是微信官方限制，新注册的账号通常无法使用网页版
- 建议使用注册时间较长的账号
- 或考虑使用企业微信

### 频繁掉线

**问题**：登录后频繁掉线

**解决方案**：
1. 启用热重载：`hot_reload: true`
2. 检查网络稳定性
3. 避免同时在手机和电脑上登录
4. 减少消息发送频率

### 无法接收消息

**问题**：Bot 无法接收微信消息

**解决方案**：
1. 检查 AIOS 是否正在运行
2. 确认登录状态
3. 检查权限配置
4. 查看日志文件

## 📚 API 参考

### 发送文本消息

```python
await adapter.send_message(
    user_id="好友昵称",
    content="Hello from AIOS!"
)
```

### 发送给群组

```python
await adapter.send_message(
    user_id="群聊名称",
    content="群消息",
    is_group=True
)
```

### 获取好友列表

```python
friends = adapter.get_friends()
for friend in friends:
    print(friend['NickName'])
```

### 获取群组列表

```python
groups = adapter.get_chatrooms()
for group in groups:
    print(group['NickName'])
```

## ⚠️ 重要提示

### 使用限制

1. **账号限制**
   - 新注册账号可能无法使用
   - 需要使用时间较长的账号
   - 企业微信不受此限制

2. **功能限制**
   - 基于网页版微信，功能有限
   - 无法发送小程序、公众号消息
   - 无法使用微信支付

3. **稳定性**
   - 可能随时被微信官方限制
   - 建议仅用于个人测试
   - 生产环境建议使用企业微信

### 替代方案

如果无法使用网页版微信，可以考虑：

1. **企业微信**
   - 更稳定的 API
   - 官方支持
   - 适合企业使用

2. **微信公众号**
   - 官方 API
   - 功能完整
   - 需要认证

3. **企业微信群机器人**
   - Webhook 方式
   - 简单易用
   - 仅支持群聊

## 🔗 相关资源

- [itchat 文档](https://itchat.readthedocs.io/)
- [微信网页版协议](https://github.com/littlecodersh/ItChat)
- [企业微信 API](https://work.weixin.qq.com/api/doc)

## 💡 最佳实践

1. **账号选择**
   - 使用注册时间长的账号
   - 避免使用主要账号
   - 定期检查登录状态

2. **消息频率**
   - 避免频繁发送消息
   - 控制消息长度
   - 使用延迟发送

3. **安全性**
   - 不要分享登录二维码
   - 定期更换登录账号
   - 启用好友验证

4. **稳定性**
   - 启用热重载
   - 监控登录状态
   - 实现自动重连

## 📝 示例代码

完整示例请参见：[examples/all_adapters_example.py](../../examples/all_adapters_example.py)

---

**更新日期**: 2026-02-27  
**版本**: 2.0.0  
**状态**: ⚠️ 受微信官方限制，建议仅用于测试
