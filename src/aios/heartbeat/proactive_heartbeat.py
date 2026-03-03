"""
Heartbeat 主动唤醒系统

定时主动检查和报告机制，让 AI 助手能够主动提醒用户。
"""

import logging
import asyncio
from pathlib import Path
from datetime import datetime, time
from typing import Optional, Callable, Tuple
import re

logger = logging.getLogger(__name__)


class ProactiveHeartbeat:
    """主动心跳系统"""
    
    def __init__(
        self,
        workspace_path: Path,
        interval: str = "30m",
        active_hours: Optional[Tuple[str, str]] = None,
        checklist_file: str = "HEARTBEAT.md",
        callback: Optional[Callable] = None
    ):
        """
        初始化主动心跳系统
        
        Args:
            workspace_path: 工作空间路径
            interval: 检查间隔，如 "30m", "1h", "2h"
            active_hours: 活跃时间段，如 ("08:00", "22:00")
            checklist_file: 检查清单文件名
            callback: 心跳回调函数
        """
        self.workspace_path = workspace_path
        self.interval_seconds = self._parse_interval(interval)
        self.active_hours = active_hours
        self.checklist_file = workspace_path / checklist_file
        self.callback = callback
        
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        # 创建示例检查清单
        if not self.checklist_file.exists():
            self._create_example_checklist()
    
    def _parse_interval(self, interval: str) -> int:
        """
        解析时间间隔字符串
        
        Args:
            interval: 时间间隔，如 "30s", "30m", "1h", "2h"
            
        Returns:
            秒数
        """
        match = re.match(r'(\d+)([smh])', interval.lower())
        if not match:
            raise ValueError(f"无效的时间间隔格式: {interval}")
        
        value, unit = match.groups()
        value = int(value)
        
        if unit == 's':
            return value
        elif unit == 'm':
            return value * 60
        elif unit == 'h':
            return value * 3600
        
        raise ValueError(f"不支持的时间单位: {unit}")

    def _create_example_checklist(self):
        """创建示例检查清单"""
        content = """# 心跳检查清单

这个文件定义了心跳检查时要执行的任务。

## 检查项目

### 1. 消息检查
- 检查是否有新的重要消息
- 查看未读通知

### 2. 日程检查
- 查看日历上的下一个事件
- 检查即将到来的会议（未来 1 小时内）

### 3. 系统监控
- 检查系统资源使用情况
- 监控磁盘空间

### 4. 任务提醒
- 检查待办事项
- 提醒即将到期的任务

## 响应规则

如果一切正常，返回: `HEARTBEAT_OK`

如果有需要注意的事项，返回具体的提醒信息。

## 示例

```
检查完成：
- 无新消息
- 下一个事件：团队会议（14:00）
- 系统状态正常
- 无紧急任务

HEARTBEAT_OK
```

---
*最后更新: {date}*
""".format(date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        self.checklist_file.write_text(content, encoding='utf-8')
        logger.info(f"创建示例检查清单: {self.checklist_file}")
    
    def _is_active_time(self) -> bool:
        """
        检查当前是否在活跃时间段内
        
        Returns:
            是否在活跃时间段
        """
        if self.active_hours is None:
            return True
        
        now = datetime.now().time()
        start_str, end_str = self.active_hours
        
        # 解析时间
        start = datetime.strptime(start_str, "%H:%M").time()
        end = datetime.strptime(end_str, "%H:%M").time()
        
        # 检查是否在时间段内
        if start <= end:
            return start <= now <= end
        else:
            # 跨越午夜的情况
            return now >= start or now <= end
    
    async def _read_checklist(self) -> str:
        """
        读取检查清单
        
        Returns:
            检查清单内容
        """
        try:
            if self.checklist_file.exists():
                return self.checklist_file.read_text(encoding='utf-8')
            else:
                logger.warning(f"检查清单文件不存在: {self.checklist_file}")
                return ""
        except Exception as e:
            logger.error(f"读取检查清单失败: {e}")
            return ""
    
    async def run_heartbeat(self) -> dict:
        """
        执行一次心跳检查
        
        Returns:
            检查结果
        """
        result = {
            'timestamp': datetime.now().isoformat(),
            'active': self._is_active_time(),
            'checklist': None,
            'response': None,
            'skipped': False
        }
        
        # 检查是否在活跃时间
        if not result['active']:
            logger.debug("不在活跃时间段，跳过心跳检查")
            result['skipped'] = True
            return result
        
        # 读取检查清单
        checklist = await self._read_checklist()
        result['checklist'] = checklist
        
        # 调用回调函数
        if self.callback:
            try:
                response = await self.callback(checklist)
                result['response'] = response
                
                # 检查是否返回 HEARTBEAT_OK
                if response and 'HEARTBEAT_OK' in response:
                    logger.debug("心跳检查正常: HEARTBEAT_OK")
                else:
                    logger.info(f"心跳检查有提醒: {response[:100] if response else 'None'}")
                    
            except Exception as e:
                logger.error(f"心跳回调执行失败: {e}")
                result['response'] = f"错误: {str(e)}"
        else:
            logger.warning("未设置心跳回调函数")
        
        return result
    
    async def _heartbeat_loop(self):
        """心跳循环"""
        logger.info(f"启动心跳循环，间隔: {self.interval_seconds}秒")
        
        while self._running:
            try:
                # 执行心跳检查
                result = await self.run_heartbeat()
                
                if not result['skipped']:
                    logger.debug(f"心跳检查完成: {result['timestamp']}")
                
                # 等待下一次检查
                await asyncio.sleep(self.interval_seconds)
                
            except asyncio.CancelledError:
                logger.info("心跳循环被取消")
                break
            except Exception as e:
                logger.error(f"心跳循环错误: {e}")
                # 发生错误后等待一段时间再继续
                await asyncio.sleep(60)
    
    async def start(self):
        """启动心跳系统"""
        if self._running:
            logger.warning("心跳系统已经在运行")
            return
        
        self._running = True
        self._task = asyncio.create_task(self._heartbeat_loop())
        logger.info("心跳系统已启动")
    
    async def stop(self):
        """停止心跳系统"""
        if not self._running:
            logger.warning("心跳系统未运行")
            return
        
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        
        logger.info("心跳系统已停止")
    
    def is_running(self) -> bool:
        """检查心跳系统是否在运行"""
        return self._running
    
    async def get_status(self) -> dict:
        """
        获取心跳系统状态
        
        Returns:
            状态信息
        """
        return {
            'running': self._running,
            'interval_seconds': self.interval_seconds,
            'active_hours': self.active_hours,
            'checklist_file': str(self.checklist_file),
            'checklist_exists': self.checklist_file.exists(),
            'is_active_time': self._is_active_time()
        }


class HeartbeatManager:
    """心跳管理器，管理多个心跳实例"""
    
    def __init__(self):
        """初始化心跳管理器"""
        self.heartbeats: dict[str, ProactiveHeartbeat] = {}
    
    def add_heartbeat(
        self,
        name: str,
        workspace_path: Path,
        interval: str = "30m",
        active_hours: Optional[Tuple[str, str]] = None,
        checklist_file: str = "HEARTBEAT.md",
        callback: Optional[Callable] = None
    ) -> ProactiveHeartbeat:
        """
        添加心跳实例
        
        Args:
            name: 心跳名称
            workspace_path: 工作空间路径
            interval: 检查间隔
            active_hours: 活跃时间段
            checklist_file: 检查清单文件名
            callback: 心跳回调函数
            
        Returns:
            心跳实例
        """
        if name in self.heartbeats:
            raise ValueError(f"心跳 '{name}' 已存在")
        
        heartbeat = ProactiveHeartbeat(
            workspace_path=workspace_path,
            interval=interval,
            active_hours=active_hours,
            checklist_file=checklist_file,
            callback=callback
        )
        
        self.heartbeats[name] = heartbeat
        logger.info(f"添加心跳: {name}")
        
        return heartbeat
    
    def get_heartbeat(self, name: str) -> Optional[ProactiveHeartbeat]:
        """获取心跳实例"""
        return self.heartbeats.get(name)
    
    def remove_heartbeat(self, name: str):
        """移除心跳实例"""
        if name in self.heartbeats:
            heartbeat = self.heartbeats[name]
            if heartbeat.is_running():
                logger.warning(f"心跳 '{name}' 正在运行，请先停止")
                return False
            
            del self.heartbeats[name]
            logger.info(f"移除心跳: {name}")
            return True
        
        return False
    
    async def start_all(self):
        """启动所有心跳"""
        for name, heartbeat in self.heartbeats.items():
            if not heartbeat.is_running():
                await heartbeat.start()
                logger.info(f"启动心跳: {name}")
    
    async def stop_all(self):
        """停止所有心跳"""
        for name, heartbeat in self.heartbeats.items():
            if heartbeat.is_running():
                await heartbeat.stop()
                logger.info(f"停止心跳: {name}")
    
    async def get_all_status(self) -> dict:
        """获取所有心跳状态"""
        status = {}
        for name, heartbeat in self.heartbeats.items():
            status[name] = await heartbeat.get_status()
        return status
