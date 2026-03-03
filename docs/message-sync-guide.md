# 🔄 跨平台消息同步指南

AIOS v2 消息同步系统实现多平台之间的消息同步功能，支持广播、镜像、转发等多种同步模式。

---

## ✨ 功能特性

- ✅ 多种同步模式（广播、镜像、转发、选择性）
- ✅ 用户映射管理
- ✅ 消息过滤规则
- ✅ 同步历史记录
- ✅ 统计分析
- ✅ 灵活的规则配置

---

## 🚀 快速开始

### 基础示例

```python
from aios.adapters import AdapterManager, MessageSyncManager
from aios.adapters.message_sync import create_broadcast_rule

# 创建适配器管理器
adapter_manager = AdapterManager()

# 添加适配器
await adapter_manager.add_adapter("telegram", telegram_adapter)
await adapter_manager.add_adapter("discord", discord_adapter)

# 创建同步管理器
sync_manager = MessageSyncManager(adapter_manager)

# 创建广播规则
rule = create_broadcast_rule(
    name="telegram_to_discord",
    source_platform="telegram",
    target_platforms=["discord"],
    user_mapping={
        "telegram": {
            "123456789": {
                "discord": "987654321"
            }
        }
    }
)

# 添加规则
sync_manager.add_rule(rule)

# 启动同步管理器
sync_manager.start()

# 同步消息
await sync_manager.sync_message(message)
```

---

## 📋 同步模式

### 1. 广播模式 (BROADCAST)

从一个平台发送到多个平台。

```python
from aios.adapters.message_sync import create_broadcast_rule

rule = create_broadcast_rule(
    name="telegram_broadcast",
    source_platform="telegram",
    target_platforms=["discord", "slack"],
    user_mapping={
        "telegram": {
            "user_123": {
                "discord": "discord_user_456",
                "slack": "slack_user_789"
            }
        }
    }
)

sync_manager.add_rule(rule)
```

**使用场景**:
- 重要通知同时发送到多个平台
- 团队公告广播
- 跨平台消息分发

### 2. 镜像模式 (MIRROR)

多个平台之间双向同步。

```python
from aios.adapters.message_sync import create_mirror_rule

rule = create_mirror_rule(
    name="telegram_discord_mirror",
    platforms=["telegram", "discord"],
    user_mapping={
        "telegram": {
            "user_123": {
                "discord": "discord_user_456"
            }
        },
        "discord": {
            "discord_user_456": {
                "telegram": "user_123"
            }
        }
    }
)

sync_manager.add_rule(rule)
```

**使用场景**:
- 团队协作，保持多平台同步
- 个人多账号管理
- 跨平台对话

### 3. 转发模式 (FORWARD)

单向转发消息。

```python
from aios.adapters.message_sync import create_forward_rule

rule = create_forward_rule(
    name="telegram_to_slack",
    source_platform="telegram",
    target_platform="slack",
    user_mapping={
        "telegram": {
            "user_123": {
                "slack": "slack_user_789"
            }
        }
    },
    filters={
        "keywords": ["重要", "紧急"]
    }
)

sync_manager.add_rule(rule)
```

**使用场景**:
- 重要消息转发
- 工作消息同步到企业平台
- 特定内容过滤转发

### 4. 选择性模式 (SELECTIVE)

根据规则选择性同步。

```python
from aios.adapters.message_sync import SyncRule, SyncMode

rule = SyncRule(
    name="selective_sync",
    source_platforms={"telegram"},
    target_platforms={"discord", "slack"},
    mode=SyncMode.SELECTIVE,
    user_mapping={
        "telegram": {
            "user_123": {
                "discord": "discord_user_456",
                "slack": "slack_user_789"
            }
        }
    },
    filters={
        "users": ["user_123", "user_456"],
        "keywords": ["项目", "会议"],
        "channels": ["channel_001"]
    }
)

sync_manager.add_rule(rule)
```

**使用场景**:
- 特定用户消息同步
- 关键词过滤
- 频道/群组过滤

---

## 🗺️ 用户映射

### 基础映射

```python
user_mapping = {
    "telegram": {
        "telegram_user_id": {
            "discord": "discord_user_id",
            "slack": "slack_user_id"
        }
    }
}
```

### 多用户映射

```python
user_mapping = {
    "telegram": {
        "user_001": {
            "discord": "discord_001",
            "slack": "slack_001"
        },
        "user_002": {
            "discord": "discord_002",
            "slack": "slack_002"
        }
    }
}
```

### 双向映射（镜像模式）

```python
user_mapping = {
    "telegram": {
        "tg_user": {
            "discord": "dc_user"
        }
    },
    "discord": {
        "dc_user": {
            "telegram": "tg_user"
        }
    }
}
```

---

## 🔍 消息过滤

### 用户过滤

```python
filters = {
    "users": ["user_123", "user_456"]
}
```

### 关键词过滤

```python
filters = {
    "keywords": ["重要", "紧急", "会议"]
}
```

### 频道过滤

```python
filters = {
    "channels": ["channel_001", "channel_002"]
}
```

### 组合过滤

```python
filters = {
    "users": ["user_123"],
    "keywords": ["项目"],
    "channels": ["work_channel"]
}
```

---

## 📊 管理同步规则

### 添加规则

```python
sync_manager.add_rule(rule)
```

### 删除规则

```python
sync_manager.remove_rule("rule_name")
```

### 启用/禁用规则

```python
# 启用
sync_manager.enable_rule("rule_name")

# 禁用
sync_manager.disable_rule("rule_name")
```

### 查看规则

```python
# 获取所有规则
rules = sync_manager.rules

# 遍历规则
for name, rule in rules.items():
    print(f"{name}: {rule.mode.value}")
```

---

## 📈 同步历史和统计

### 查看同步历史

```python
# 获取最近 100 条同步记录
history = sync_manager.get_sync_history(limit=100)

# 按平台过滤
telegram_history = sync_manager.get_sync_history(
    platform="telegram",
    limit=50
)

# 查看历史记录
for sync_msg in history:
    print(f"原始平台: {sync_msg.original_message.platform}")
    print(f"目标平台: {sync_msg.target_platforms}")
    print(f"同步状态: {sync_msg.status}")
    print(f"同步时间: {sync_msg.sync_time}")
```

### 查看统计信息

```python
stats = sync_manager.get_sync_stats()

print(f"总同步次数: {stats['total_syncs']}")
print(f"活跃规则数: {stats['active_rules']}")
print(f"总规则数: {stats['total_rules']}")

# 按平台统计
for platform, data in stats['platform_stats'].items():
    print(f"\n{platform}:")
    print(f"  发送: {data['sent']}")
    print(f"  成功: {data['success']}")
    print(f"  失败: {data['failed']}")
```

---

## 💡 完整示例

### 示例 1: 团队协作同步

```python
import asyncio
from aios.adapters import (
    AdapterManager,
    MessageSyncManager,
    TelegramAdapter,
    DiscordAdapter,
    SlackAdapter
)
from aios.adapters.message_sync import create_mirror_rule

async def main():
    # 创建适配器管理器
    adapter_manager = AdapterManager()
    
    # 添加适配器
    telegram = TelegramAdapter(
        bot_token="TELEGRAM_TOKEN",
        agent_callback=lambda msg: None
    )
    discord = DiscordAdapter(
        bot_token="DISCORD_TOKEN",
        agent_callback=lambda msg: None
    )
    slack = SlackAdapter(
        bot_token="SLACK_BOT_TOKEN",
        app_token="SLACK_APP_TOKEN",
        agent_callback=lambda msg: None
    )
    
    await adapter_manager.add_adapter("telegram", telegram)
    await adapter_manager.add_adapter("discord", discord)
    await adapter_manager.add_adapter("slack", slack)
    
    # 创建同步管理器
    sync_manager = MessageSyncManager(adapter_manager)
    
    # 创建镜像规则：Telegram <-> Discord
    telegram_discord_rule = create_mirror_rule(
        name="telegram_discord_mirror",
        platforms=["telegram", "discord"],
        user_mapping={
            "telegram": {
                "123456789": {
                    "discord": "987654321"
                }
            },
            "discord": {
                "987654321": {
                    "telegram": "123456789"
                }
            }
        }
    )
    
    # 创建转发规则：Telegram -> Slack（仅重要消息）
    telegram_slack_rule = create_forward_rule(
        name="telegram_to_slack_important",
        source_platform="telegram",
        target_platform="slack",
        user_mapping={
            "telegram": {
                "123456789": {
                    "slack": "U123ABC456"
                }
            }
        },
        filters={
            "keywords": ["重要", "紧急", "@all"]
        }
    )
    
    # 添加规则
    sync_manager.add_rule(telegram_discord_rule)
    sync_manager.add_rule(telegram_slack_rule)
    
    # 启动
    await adapter_manager.start_all()
    sync_manager.start()
    
    print("消息同步系统已启动")
    print(f"活跃规则: {len([r for r in sync_manager.rules.values() if r.enabled])}")
    
    # 保持运行
    try:
        while True:
            await asyncio.sleep(60)
            
            # 每分钟输出统计
            stats = sync_manager.get_sync_stats()
            print(f"\n统计: 总同步 {stats['total_syncs']} 次")
    except KeyboardInterrupt:
        print("\n正在停止...")
        sync_manager.stop()
        await adapter_manager.stop_all()

if __name__ == "__main__":
    asyncio.run(main())
```

### 示例 2: 个人多账号同步

```python
from aios.adapters.message_sync import SyncRule, SyncMode

# 创建个人账号同步规则
personal_sync = SyncRule(
    name="personal_accounts_sync",
    source_platforms={"telegram", "whatsapp"},
    target_platforms={"telegram", "whatsapp"},
    mode=SyncMode.MIRROR,
    user_mapping={
        "telegram": {
            "my_telegram_id": {
                "whatsapp": "+8613800138000"
            }
        },
        "whatsapp": {
            "+8613800138000": {
                "telegram": "my_telegram_id"
            }
        }
    }
)

sync_manager.add_rule(personal_sync)
```

### 示例 3: 工作消息过滤

```python
from aios.adapters.message_sync import create_forward_rule

# 工作相关消息转发到企业平台
work_sync = create_forward_rule(
    name="work_messages_to_slack",
    source_platform="telegram",
    target_platform="slack",
    user_mapping={
        "telegram": {
            "personal_tg_id": {
                "slack": "work_slack_id"
            }
        }
    },
    filters={
        "keywords": ["工作", "项目", "会议", "deadline"],
        "channels": ["work_group_id"]
    }
)

sync_manager.add_rule(work_sync)
```

---

## 🔧 高级配置

### 自定义同步规则

```python
from aios.adapters.message_sync import SyncRule, SyncMode

class CustomSyncRule(SyncRule):
    def matches(self, message: AdapterMessage) -> bool:
        """自定义匹配逻辑"""
        # 只同步工作时间的消息
        from datetime import datetime
        hour = datetime.now().hour
        if hour < 9 or hour > 18:
            return False
        
        # 调用父类匹配
        return super().matches(message)

# 使用自定义规则
custom_rule = CustomSyncRule(
    name="work_hours_sync",
    source_platforms={"telegram"},
    target_platforms={"slack"},
    mode=SyncMode.FORWARD,
    user_mapping={...}
)
```

### 消息格式化

```python
class CustomMessageSyncManager(MessageSyncManager):
    def _format_sync_message(
        self,
        message: AdapterMessage,
        target_platform: str
    ) -> str:
        """自定义消息格式"""
        # 添加时间戳
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M")
        
        # 添加来源标识
        source = message.platform.upper()
        
        # 格式化消息
        return f"[{timestamp}] [{source}]\n{message.content}"
```

---

## 🐛 故障排除

### 消息未同步

**检查项**:
1. 规则是否启用
2. 用户映射是否正确
3. 过滤器是否过于严格
4. 目标适配器是否运行

```python
# 检查规则状态
rule = sync_manager.rules.get("rule_name")
if rule:
    print(f"规则启用: {rule.enabled}")
    print(f"源平台: {rule.source_platforms}")
    print(f"目标平台: {rule.target_platforms}")
```

### 同步延迟

**原因**:
- 网络延迟
- API 限流
- 消息队列积压

**解决方案**:
```python
# 查看同步历史，分析延迟
history = sync_manager.get_sync_history(limit=10)
for sync_msg in history:
    delay = (datetime.now() - sync_msg.sync_time).total_seconds()
    print(f"延迟: {delay}秒")
```

### 部分平台同步失败

**检查**:
```python
# 查看失败的平台
stats = sync_manager.get_sync_stats()
for platform, data in stats['platform_stats'].items():
    if data['failed'] > 0:
        print(f"{platform}: {data['failed']} 次失败")
```

---

## 📚 API 参考

### MessageSyncManager

```python
class MessageSyncManager:
    def __init__(self, adapter_manager: AdapterManager)
    
    def add_rule(self, rule: SyncRule) -> None
    def remove_rule(self, rule_name: str) -> bool
    def enable_rule(self, rule_name: str) -> bool
    def disable_rule(self, rule_name: str) -> bool
    
    async def sync_message(self, message: AdapterMessage) -> Dict[str, bool]
    
    def get_sync_history(
        self,
        platform: Optional[str] = None,
        limit: int = 100
    ) -> List[SyncMessage]
    
    def get_sync_stats(self) -> Dict[str, Any]
    
    def start(self) -> None
    def stop(self) -> None
    def is_running(self) -> bool
```

### SyncRule

```python
@dataclass
class SyncRule:
    name: str
    source_platforms: Set[str]
    target_platforms: Set[str]
    mode: SyncMode
    user_mapping: Dict[str, Dict[str, str]]
    enabled: bool = True
    filters: Dict[str, Any] = field(default_factory=dict)
    
    def matches(self, message: AdapterMessage) -> bool
    def get_target_user_id(
        self,
        source_platform: str,
        source_user_id: str,
        target_platform: str
    ) -> Optional[str]
```

### 便捷函数

```python
def create_broadcast_rule(
    name: str,
    source_platform: str,
    target_platforms: List[str],
    user_mapping: Dict[str, Dict[str, str]]
) -> SyncRule

def create_mirror_rule(
    name: str,
    platforms: List[str],
    user_mapping: Dict[str, Dict[str, str]]
) -> SyncRule

def create_forward_rule(
    name: str,
    source_platform: str,
    target_platform: str,
    user_mapping: Dict[str, Dict[str, str]],
    filters: Optional[Dict[str, Any]] = None
) -> SyncRule
```

---

## 💡 最佳实践

### 1. 合理使用过滤器

避免同步所有消息，使用过滤器减少噪音：
```python
filters = {
    "keywords": ["重要", "紧急"],
    "users": ["boss_id", "team_lead_id"]
}
```

### 2. 监控同步状态

定期检查同步统计：
```python
async def monitor_sync():
    while True:
        await asyncio.sleep(300)  # 每5分钟
        stats = sync_manager.get_sync_stats()
        
        # 检查失败率
        for platform, data in stats['platform_stats'].items():
            if data['sent'] > 0:
                fail_rate = data['failed'] / data['sent']
                if fail_rate > 0.1:  # 失败率超过10%
                    logger.warning(f"{platform} 同步失败率过高: {fail_rate:.1%}")
```

### 3. 用户映射管理

使用配置文件管理用户映射：
```yaml
# config/user_mapping.yaml
mappings:
  user_001:
    telegram: "123456789"
    discord: "987654321"
    slack: "U123ABC456"
  user_002:
    telegram: "111222333"
    discord: "444555666"
```

### 4. 错误处理

```python
try:
    results = await sync_manager.sync_message(message)
    
    # 检查失败的平台
    failed_platforms = [p for p, success in results.items() if not success]
    if failed_platforms:
        logger.error(f"同步失败: {failed_platforms}")
except Exception as e:
    logger.error(f"同步异常: {e}")
```

---

## 🔗 相关文档

- [适配器系统文档](../api-reference.md)
- [Telegram 适配器](adapters/telegram-guide.md)
- [Discord 适配器](adapters/discord-guide.md)
- [WhatsApp 适配器](adapters/whatsapp-guide.md)
- [Slack 适配器](adapters/slack-guide.md)

---

**更新时间**: 2026-03-03  
**版本**: 1.0.0
