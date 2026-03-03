"""
主动提醒系统

支持定时提醒、智能通知等主动功能。
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Awaitable
from dataclasses import dataclass, field
from pathlib import Path
import json

logger = logging.getLogger(__name__)


@dataclass
class Reminder:
    """提醒"""
    id: str
    user_id: str
    platform: str
    title: str
    message: str
    trigger_time: datetime
    repeat: Optional[str] = None  # daily, weekly, monthly
    active: bool = True
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'platform': self.platform,
            'title': self.title,
            'message': self.message,
            'trigger_time': self.trigger_time.isoformat(),
            'repeat': self.repeat,
            'active': self.active,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Reminder':
        data['trigger_time'] = datetime.fromisoformat(data['trigger_time'])
        return cls(**data)


class ReminderSystem:
    """主动提醒系统"""
    
    def __init__(self, data_dir: Path, send_callback: Callable):
        """
        初始化提醒系统
        
        Args:
            data_dir: 数据目录
            send_callback: 发送消息的回调函数 (platform, user_id, title, message)
        """
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reminders_file = data_dir / "reminders.json"
        self.send_callback = send_callback
        
        self.reminders: Dict[str, Reminder] = {}
        self._running = False
        self._task = None
        
        self._load_reminders()
    
    def _load_reminders(self):
        """加载提醒"""
        if self.reminders_file.exists():
            try:
                data = json.loads(self.reminders_file.read_text())
                self.reminders = {
                    r['id']: Reminder.from_dict(r)
                    for r in data
                }
                logger.info(f"📋 加载了 {len(self.reminders)} 个提醒")
            except Exception as e:
                logger.error(f"❌ 加载提醒失败: {e}")
    
    def _save_reminders(self):
        """保存提醒"""
        try:
            data = [r.to_dict() for r in self.reminders.values()]
            self.reminders_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        except Exception as e:
            logger.error(f"❌ 保存提醒失败: {e}")
    
    async def start(self):
        """启动提醒系统"""
        if self._running:
            return
        
        logger.info("🚀 启动主动提醒系统...")
        self._running = True
        self._task = asyncio.create_task(self._check_loop())
        logger.info("✅ 主动提醒系统已启动")
    
    async def stop(self):
        """停止提醒系统"""
        if not self._running:
            return
        
        logger.info("🛑 停止主动提醒系统...")
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("✅ 主动提醒系统已停止")
    
    async def _check_loop(self):
        """检查循环"""
        while self._running:
            try:
                await self._check_reminders()
                await asyncio.sleep(60)  # 每分钟检查一次
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"❌ 检查提醒时出错: {e}")
                await asyncio.sleep(60)
    
    async def _check_reminders(self):
        """检查并触发提醒"""
        now = datetime.now()
        
        for reminder in list(self.reminders.values()):
            if not reminder.active:
                continue
            
            # 检查是否到时间
            if reminder.trigger_time <= now:
                await self._trigger_reminder(reminder)
                
                # 处理重复提醒
                if reminder.repeat:
                    reminder.trigger_time = self._calculate_next_time(
                        reminder.trigger_time,
                        reminder.repeat
                    )
                    self._save_reminders()
                else:
                    # 一次性提醒，删除
                    del self.reminders[reminder.id]
                    self._save_reminders()
    
    async def _trigger_reminder(self, reminder: Reminder):
        """触发提醒"""
        try:
            logger.info(f"🔔 触发提醒: {reminder.title} -> {reminder.user_id}")
            
            await self.send_callback(
                reminder.platform,
                reminder.user_id,
                reminder.title,
                reminder.message
            )
            
        except Exception as e:
            logger.error(f"❌ 触发提醒失败: {e}")
    
    def _calculate_next_time(self, current: datetime, repeat: str) -> datetime:
        """计算下次触发时间"""
        if repeat == 'daily':
            return current + timedelta(days=1)
        elif repeat == 'weekly':
            return current + timedelta(weeks=1)
        elif repeat == 'monthly':
            # 简单处理，加30天
            return current + timedelta(days=30)
        else:
            return current
    
    def add_reminder(
        self,
        user_id: str,
        platform: str,
        title: str,
        message: str,
        trigger_time: datetime,
        repeat: Optional[str] = None
    ) -> str:
        """
        添加提醒
        
        Args:
            user_id: 用户 ID
            platform: 平台名称
            title: 提醒标题
            message: 提醒内容
            trigger_time: 触发时间
            repeat: 重复类型（daily, weekly, monthly）
            
        Returns:
            提醒 ID
        """
        import uuid
        
        reminder_id = str(uuid.uuid4())
        reminder = Reminder(
            id=reminder_id,
            user_id=user_id,
            platform=platform,
            title=title,
            message=message,
            trigger_time=trigger_time,
            repeat=repeat
        )
        
        self.reminders[reminder_id] = reminder
        self._save_reminders()
        
        logger.info(f"✅ 添加提醒: {title} ({trigger_time})")
        return reminder_id
    
    def remove_reminder(self, reminder_id: str) -> bool:
        """删除提醒"""
        if reminder_id in self.reminders:
            del self.reminders[reminder_id]
            self._save_reminders()
            logger.info(f"✅ 删除提醒: {reminder_id}")
            return True
        return False
    
    def get_user_reminders(self, user_id: str, platform: str) -> List[Reminder]:
        """获取用户的提醒"""
        return [
            r for r in self.reminders.values()
            if r.user_id == user_id and r.platform == platform and r.active
        ]
    
    def list_reminders(self) -> List[Reminder]:
        """列出所有提醒"""
        return list(self.reminders.values())
