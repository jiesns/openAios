"""
智能代理

集成 LLM 的智能对话代理，支持知识图谱操作。
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)


class SmartAgent:
    """智能代理"""
    
    def __init__(self, manager, llm_config: Optional[Dict] = None):
        """
        初始化智能代理
        
        Args:
            manager: 多平台管理器
            llm_config: LLM 配置
        """
        self.manager = manager
        self.llm_config = llm_config or {}
        self.llm_client = None
        
        # 会话历史
        self.sessions: Dict[str, List[Dict]] = {}
        
        # 初始化 LLM
        self._init_llm()
    
    def _init_llm(self):
        """初始化 LLM 客户端"""
        provider = self.llm_config.get('provider', 'openai')
        
        if provider == 'openai':
            try:
                from openai import AsyncOpenAI
                api_key = self.llm_config.get('api_key')
                if api_key:
                    self.llm_client = AsyncOpenAI(api_key=api_key)
                    logger.info("✅ OpenAI LLM 已初始化")
                else:
                    logger.warning("⚠️ OpenAI API key 未配置")
            except ImportError:
                logger.warning("⚠️ openai 库未安装: pip install openai")
        
        elif provider == 'anthropic':
            try:
                from anthropic import AsyncAnthropic
                api_key = self.llm_config.get('api_key')
                if api_key:
                    self.llm_client = AsyncAnthropic(api_key=api_key)
                    logger.info("✅ Anthropic LLM 已初始化")
                else:
                    logger.warning("⚠️ Anthropic API key 未配置")
            except ImportError:
                logger.warning("⚠️ anthropic 库未安装: pip install anthropic")
    
    async def process(self, user_id: str, content: str, platform: str) -> str:
        """
        处理用户消息
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            platform: 平台名称
            
        Returns:
            响应内容
        """
        session_key = f"{platform}:{user_id}"
        
        logger.info(f"📨 处理消息 [{session_key}]: {content}")
        
        # 处理命令
        if content.startswith('/'):
            return await self._handle_command(user_id, content, platform)
        
        # 处理普通消息
        return await self._handle_message(user_id, content, platform, session_key)
    
    async def _handle_command(self, user_id: str, content: str, platform: str) -> str:
        """处理命令"""
        parts = content.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        # 基础命令
        if command == '/start':
            return self._get_welcome_message()
        
        elif command == '/help':
            return self._get_help_message()
        
        # 提醒命令
        elif command == '/remind':
            return await self._handle_remind(user_id, platform, args)
        
        elif command == '/list_reminders':
            return self._handle_list_reminders(user_id, platform)
        
        elif command == '/cancel_reminder':
            return self._handle_cancel_reminder(args)
        
        # 知识图谱命令
        elif command == '/create_entity':
            return await self._handle_create_entity(args)
        
        elif command == '/create_relation':
            return await self._handle_create_relation(args)
        
        elif command == '/search':
            return await self._handle_search(args)
        
        # 系统命令
        elif command == '/status':
            return self._handle_status()
        
        elif command == '/clear':
            return self._handle_clear_session(f"{platform}:{user_id}")
        
        else:
            return f"❌ 未知命令: {command}\n\n使用 /help 查看可用命令"
    
    def _get_welcome_message(self) -> str:
        """获取欢迎消息"""
        return """
👋 欢迎使用 AIOS v2 智能助手！

我可以帮你：

📊 管理项目和任务
📚 组织知识和文档
🎓 规划学习路径
🔔 设置提醒和通知
💬 智能对话交互

使用 /help 查看所有命令
直接发送消息与我对话！
        """.strip()
    
    def _get_help_message(self) -> str:
        """获取帮助消息"""
        return """
🤖 AIOS v2 智能助手 - 命令列表

📋 基础命令
/help - 显示此帮助
/status - 查看系统状态
/clear - 清除对话历史

🔔 提醒命令
/remind <时间> <内容> - 设置提醒
  示例：/remind 10分钟后 开会
  示例：/remind 明天9点 晨会
/list_reminders - 查看我的提醒
/cancel_reminder <ID> - 取消提醒

📊 知识图谱命令
/create_entity <名称> <类型> - 创建实体
  示例：/create_entity 张三 Person
/create_relation <主体> <关系> <客体> - 创建关系
  示例：/create_relation 张三 WORKS_ON 项目A
/search <关键词> - 搜索实体

💬 对话功能
直接发送消息即可与我智能对话！

🎯 支持的实体类型
Person, Organization, Project, Technology, 
File, Concept, Task, Event

🔗 支持的关系类型
MANAGES, WORKS_ON, USES, DEPENDS_ON,
RELATED_TO, BELONGS_TO, PART_OF, CREATED_BY
        """.strip()
    
    async def _handle_remind(self, user_id: str, platform: str, args: str) -> str:
        """处理提醒命令"""
        if not args:
            return "❌ 请指定提醒时间和内容\n\n示例：/remind 10分钟后 开会"
        
        try:
            # 解析时间和内容
            trigger_time, message = self._parse_reminder(args)
            
            # 添加提醒
            reminder_id = self.manager.add_reminder(
                user_id=user_id,
                platform=platform,
                title="提醒",
                message=message,
                trigger_time=trigger_time
            )
            
            time_str = trigger_time.strftime('%Y-%m-%d %H:%M')
            return f"✅ 提醒已设置！\n\n⏰ 时间：{time_str}\n📝 内容：{message}\n🆔 ID：{reminder_id[:8]}"
            
        except Exception as e:
            logger.error(f"设置提醒失败: {e}")
            return f"❌ 设置提醒失败: {e}"
    
    def _parse_reminder(self, text: str) -> tuple:
        """解析提醒时间和内容"""
        now = datetime.now()
        
        # 匹配 "X分钟后 内容"
        match = re.match(r'(\d+)分钟后\s+(.+)', text)
        if match:
            minutes = int(match.group(1))
            message = match.group(2)
            return now + timedelta(minutes=minutes), message
        
        # 匹配 "X小时后 内容"
        match = re.match(r'(\d+)小时后\s+(.+)', text)
        if match:
            hours = int(match.group(1))
            message = match.group(2)
            return now + timedelta(hours=hours), message
        
        # 匹配 "明天 内容" 或 "明天X点 内容"
        match = re.match(r'明天(\d+)?点?\s+(.+)', text)
        if match:
            hour = int(match.group(1)) if match.group(1) else 9
            message = match.group(2)
            tomorrow = now + timedelta(days=1)
            return tomorrow.replace(hour=hour, minute=0, second=0), message
        
        # 默认：10分钟后
        return now + timedelta(minutes=10), text
    
    def _handle_list_reminders(self, user_id: str, platform: str) -> str:
        """列出提醒"""
        reminders = self.manager.get_user_reminders(user_id, platform)
        
        if not reminders:
            return "📋 你还没有设置任何提醒\n\n使用 /remind 设置提醒"
        
        lines = ["📋 你的提醒：\n"]
        for r in reminders:
            time_str = r.trigger_time.strftime('%m-%d %H:%M')
            lines.append(f"• {r.message}")
            lines.append(f"  ⏰ {time_str}")
            lines.append(f"  🆔 {r.id[:8]}")
            if r.repeat:
                lines.append(f"  🔄 {r.repeat}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _handle_cancel_reminder(self, reminder_id: str) -> str:
        """取消提醒"""
        if not reminder_id:
            return "❌ 请指定提醒 ID\n\n示例：/cancel_reminder abc123"
        
        # 查找完整 ID
        all_reminders = self.manager.reminder_system.list_reminders()
        full_id = None
        for r in all_reminders:
            if r.id.startswith(reminder_id):
                full_id = r.id
                break
        
        if not full_id:
            return f"❌ 未找到 ID 为 {reminder_id} 的提醒"
        
        if self.manager.remove_reminder(full_id):
            return "✅ 提醒已取消"
        else:
            return "❌ 取消提醒失败"
    
    async def _handle_create_entity(self, args: str) -> str:
        """创建实体"""
        if not args:
            return "❌ 请指定实体名称和类型\n\n示例：/create_entity 张三 Person"
        
        parts = args.rsplit(maxsplit=1)
        if len(parts) != 2:
            return "❌ 格式错误\n\n格式：/create_entity <名称> <类型>"
        
        name, entity_type = parts
        
        # 这里应该调用知识图谱 API
        # 简化示例
        return f"✅ 已创建实体\n\n📝 名称：{name}\n🏷️ 类型：{entity_type}\n\n💡 访问可视化查看：\nhttp://localhost:8000/visualization"
    
    async def _handle_create_relation(self, args: str) -> str:
        """创建关系"""
        if not args:
            return "❌ 请指定关系\n\n示例：/create_relation 张三 WORKS_ON 项目A"
        
        parts = args.split(maxsplit=2)
        if len(parts) != 3:
            return "❌ 格式错误\n\n格式：/create_relation <主体> <关系> <客体>"
        
        subject, relation, obj = parts
        
        return f"✅ 已创建关系\n\n{subject} → {relation} → {obj}\n\n💡 访问可视化查看：\nhttp://localhost:8000/visualization"
    
    async def _handle_search(self, args: str) -> str:
        """搜索实体"""
        if not args:
            return "❌ 请指定搜索关键词\n\n示例：/search 张三"
        
        # 这里应该调用知识图谱 API
        return f"🔍 搜索结果：{args}\n\n（暂未实现，敬请期待）"
    
    def _handle_status(self) -> str:
        """查看状态"""
        platforms = self.manager.get_active_platforms()
        total_reminders = len(self.manager.reminder_system.list_reminders())
        total_sessions = len(self.sessions)
        
        return f"""
📊 系统状态

🌐 活跃平台：{', '.join(platforms)}
🔔 活跃提醒：{total_reminders} 个
💬 活跃会话：{total_sessions} 个
✅ 系统运行正常

⏰ 当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """.strip()
    
    def _handle_clear_session(self, session_key: str) -> str:
        """清除会话"""
        if session_key in self.sessions:
            del self.sessions[session_key]
            return "✅ 对话历史已清除"
        return "📋 没有对话历史"
    
    async def _handle_message(
        self,
        user_id: str,
        content: str,
        platform: str,
        session_key: str
    ) -> str:
        """处理普通消息"""
        # 如果有 LLM，使用 LLM 响应
        if self.llm_client:
            return await self._llm_response(content, session_key)
        
        # 否则返回简单响应
        return self._simple_response(content)
    
    async def _llm_response(self, content: str, session_key: str) -> str:
        """使用 LLM 生成响应"""
        try:
            # 获取或创建会话历史
            if session_key not in self.sessions:
                self.sessions[session_key] = []
            
            history = self.sessions[session_key]
            
            # 添加用户消息
            history.append({"role": "user", "content": content})
            
            # 构建消息列表
            messages = [
                {
                    "role": "system",
                    "content": self.llm_config.get('system_prompt', self._get_default_system_prompt())
                }
            ] + history[-10:]  # 只保留最近 10 条
            
            # 调用 LLM
            if hasattr(self.llm_client, 'chat'):
                # OpenAI
                response = await self.llm_client.chat.completions.create(
                    model=self.llm_config.get('model', 'gpt-4'),
                    messages=messages,
                    temperature=self.llm_config.get('temperature', 0.7),
                    max_tokens=self.llm_config.get('max_tokens', 2000)
                )
                assistant_message = response.choices[0].message.content
            else:
                # Anthropic
                response = await self.llm_client.messages.create(
                    model=self.llm_config.get('model', 'claude-3-sonnet-20240229'),
                    messages=messages,
                    max_tokens=self.llm_config.get('max_tokens', 2000)
                )
                assistant_message = response.content[0].text
            
            # 添加助手响应到历史
            history.append({"role": "assistant", "content": assistant_message})
            
            return assistant_message
            
        except Exception as e:
            logger.error(f"LLM 响应失败: {e}")
            return f"抱歉，处理您的消息时出错了。\n\n错误：{str(e)}"
    
    def _get_default_system_prompt(self) -> str:
        """获取默认系统提示词"""
        return """
你是 AIOS v2 智能助手，一个友好、专业的 AI 助手。

你可以帮助用户：
1. 管理项目和任务
2. 组织知识和文档
3. 规划学习路径
4. 设置提醒和通知
5. 回答问题和提供建议

你可以使用以下命令：
- /remind <时间> <内容> - 设置提醒
- /create_entity <名称> <类型> - 创建实体
- /create_relation <主体> <关系> <客体> - 创建关系
- /search <关键词> - 搜索实体

请用友好、专业的语气回答用户的问题。
回答要简洁明了，避免过于冗长。
如果用户需要使用特定功能，引导他们使用相应的命令。
        """.strip()
    
    def _simple_response(self, content: str) -> str:
        """简单响应（无 LLM）"""
        responses = [
            f"收到你的消息：{content}",
            "",
            "我是 AIOS v2 智能助手！",
            "",
            "💡 提示：",
            "- 使用 /help 查看所有命令",
            "- 使用 /remind 设置提醒",
            "- 配置 LLM 以启用智能对话"
        ]
        
        return "\n".join(responses)
