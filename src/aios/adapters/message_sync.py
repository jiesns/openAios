"""
跨平台消息同步

实现多平台之间的消息同步功能。
"""

import asyncio
import logging
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .base import AdapterMessage


logger = logging.getLogger(__name__)


class SyncMode(Enum):
    """同步模式"""
    BROADCAST = "broadcast"  # 广播：发送到所有平台
    MIRROR = "mirror"        # 镜像：双向同步
    FORWARD = "forward"      # 转发：单向转发
    SELECTIVE = "selective"  # 选择性：根据规则同步


@dataclass
class SyncRule:
    """同步规则"""
    name: str
    source_platforms: Set[str]
    target_platforms: Set[str]
    mode: SyncMode
    user_mapping: Dict[str, Dict[str, str]] = field(default_factory=dict)  # {platform: {user_id: target_user_id}}
    enabled: bool = True
    filters: Dict[str, Any] = field(default_factory=dict)
    
    def matches(self, message: AdapterMessage) -> bool:
        """检查消息是否匹配规则"""
        # 检查平台
        if message.platform not in self.source_platforms:
            return False
        
        # 检查过滤器
        if self.filters:
            # 用户过滤
            if "users" in self.filters:
                if message.user_id not in self.filters["users"]:
                    return False
            
            # 内容过滤
            if "keywords" in self.filters:
                keywords = self.filters["keywords"]
                if not any(kw in message.content for kw in keywords):
                    return False
            
            # 频道过滤
            if "channels" in self.filters:
                if message.channel_id not in self.filters["channels"]:
                    return False
        
        return True
    
    def get_target_user_id(self, source_platform: str, source_user_id: str, target_platform: str) -> Optional[str]:
        """获取目标用户 ID"""
        if source_platform in self.user_mapping:
            platform_mapping = self.user_mapping[source_platform]
            if source_user_id in platform_mapping:
                return platform_mapping[source_user_id].get(target_platform)
        return None


@dataclass
class SyncMessage:
    """同步消息"""
    original_message: AdapterMessage
    target_platforms: Set[str]
    target_user_ids: Dict[str, str]  # {platform: user_id}
    sync_time: datetime = field(default_factory=datetime.now)
    status: Dict[str, bool] = field(default_factory=dict)  # {platform: success}


class MessageSyncManager:
    """消息同步管理器"""
    
    def __init__(self, adapter_manager):
        """
        初始化同步管理器
        
        Args:
            adapter_manager: 适配器管理器实例
        """
        self.adapter_manager = adapter_manager
        self.rules: Dict[str, SyncRule] = {}
        self.sync_history: List[SyncMessage] = []
        self.max_history = 1000
        self._running = False
        
        logger.info("消息同步管理器已初始化")
    
    def add_rule(self, rule: SyncRule) -> None:
        """
        添加同步规则
        
        Args:
            rule: 同步规则
        """
        self.rules[rule.name] = rule
        logger.info(f"添加同步规则: {rule.name} ({rule.mode.value})")
    
    def remove_rule(self, rule_name: str) -> bool:
        """
        删除同步规则
        
        Args:
            rule_name: 规则名称
            
        Returns:
            是否成功删除
        """
        if rule_name in self.rules:
            del self.rules[rule_name]
            logger.info(f"删除同步规则: {rule_name}")
            return True
        return False
    
    def enable_rule(self, rule_name: str) -> bool:
        """启用规则"""
        if rule_name in self.rules:
            self.rules[rule_name].enabled = True
            logger.info(f"启用同步规则: {rule_name}")
            return True
        return False
    
    def disable_rule(self, rule_name: str) -> bool:
        """禁用规则"""
        if rule_name in self.rules:
            self.rules[rule_name].enabled = False
            logger.info(f"禁用同步规则: {rule_name}")
            return True
        return False
    
    async def sync_message(self, message: AdapterMessage) -> Dict[str, bool]:
        """
        同步消息到其他平台
        
        Args:
            message: 原始消息
            
        Returns:
            同步结果 {platform: success}
        """
        if not self._running:
            logger.warning("消息同步管理器未运行")
            return {}
        
        results = {}
        
        # 查找匹配的规则
        for rule_name, rule in self.rules.items():
            if not rule.enabled:
                continue
            
            if not rule.matches(message):
                continue
            
            logger.debug(f"消息匹配规则: {rule_name}")
            
            # 根据模式同步
            if rule.mode == SyncMode.BROADCAST:
                result = await self._broadcast_message(message, rule)
            elif rule.mode == SyncMode.MIRROR:
                result = await self._mirror_message(message, rule)
            elif rule.mode == SyncMode.FORWARD:
                result = await self._forward_message(message, rule)
            elif rule.mode == SyncMode.SELECTIVE:
                result = await self._selective_sync(message, rule)
            else:
                logger.warning(f"未知的同步模式: {rule.mode}")
                continue
            
            results.update(result)
        
        # 记录同步历史
        if results:
            sync_msg = SyncMessage(
                original_message=message,
                target_platforms=set(results.keys()),
                target_user_ids={},
                status=results
            )
            self._add_to_history(sync_msg)
        
        return results
    
    async def _broadcast_message(
        self,
        message: AdapterMessage,
        rule: SyncRule
    ) -> Dict[str, bool]:
        """广播消息到所有目标平台"""
        results = {}
        
        for target_platform in rule.target_platforms:
            if target_platform == message.platform:
                continue  # 跳过源平台
            
            adapter = self.adapter_manager.get_adapter(target_platform)
            if not adapter:
                logger.warning(f"适配器不存在: {target_platform}")
                results[target_platform] = False
                continue
            
            # 获取目标用户 ID
            target_user_id = rule.get_target_user_id(
                message.platform,
                message.user_id,
                target_platform
            )
            
            if not target_user_id:
                logger.warning(
                    f"未找到用户映射: {message.platform}:{message.user_id} -> {target_platform}"
                )
                results[target_platform] = False
                continue
            
            # 构建同步消息
            sync_content = self._format_sync_message(message, target_platform)
            
            # 发送消息
            success = await adapter.send_message(target_user_id, sync_content)
            results[target_platform] = success
            
            if success:
                logger.info(
                    f"消息已同步: {message.platform} -> {target_platform}"
                )
            else:
                logger.error(
                    f"消息同步失败: {message.platform} -> {target_platform}"
                )
        
        return results
    
    async def _mirror_message(
        self,
        message: AdapterMessage,
        rule: SyncRule
    ) -> Dict[str, bool]:
        """镜像消息（双向同步）"""
        # 镜像模式与广播类似，但会记录双向映射
        return await self._broadcast_message(message, rule)
    
    async def _forward_message(
        self,
        message: AdapterMessage,
        rule: SyncRule
    ) -> Dict[str, bool]:
        """转发消息（单向）"""
        # 转发模式与广播类似
        return await self._broadcast_message(message, rule)
    
    async def _selective_sync(
        self,
        message: AdapterMessage,
        rule: SyncRule
    ) -> Dict[str, bool]:
        """选择性同步"""
        # 选择性同步根据规则的过滤器决定
        return await self._broadcast_message(message, rule)
    
    def _format_sync_message(
        self,
        message: AdapterMessage,
        target_platform: str
    ) -> str:
        """
        格式化同步消息
        
        Args:
            message: 原始消息
            target_platform: 目标平台
            
        Returns:
            格式化后的消息内容
        """
        # 添加来源标识
        platform_names = {
            "telegram": "Telegram",
            "discord": "Discord",
            "whatsapp": "WhatsApp",
            "slack": "Slack",
            "wechat": "微信",
            "dingtalk": "钉钉",
            "feishu": "飞书"
        }
        
        source_name = platform_names.get(message.platform, message.platform)
        
        # 格式化消息
        formatted = f"[来自 {source_name}]\n\n{message.content}"
        
        return formatted
    
    def _add_to_history(self, sync_msg: SyncMessage) -> None:
        """添加到历史记录"""
        self.sync_history.append(sync_msg)
        
        # 限制历史记录数量
        if len(self.sync_history) > self.max_history:
            self.sync_history = self.sync_history[-self.max_history:]
    
    def get_sync_history(
        self,
        platform: Optional[str] = None,
        limit: int = 100
    ) -> List[SyncMessage]:
        """
        获取同步历史
        
        Args:
            platform: 平台过滤（可选）
            limit: 返回数量限制
            
        Returns:
            同步消息列表
        """
        history = self.sync_history
        
        if platform:
            history = [
                msg for msg in history
                if msg.original_message.platform == platform
                or platform in msg.target_platforms
            ]
        
        return history[-limit:]
    
    def get_sync_stats(self) -> Dict[str, Any]:
        """
        获取同步统计
        
        Returns:
            统计信息
        """
        total_syncs = len(self.sync_history)
        
        # 按平台统计
        platform_stats = {}
        for sync_msg in self.sync_history:
            source = sync_msg.original_message.platform
            
            if source not in platform_stats:
                platform_stats[source] = {
                    "sent": 0,
                    "success": 0,
                    "failed": 0
                }
            
            platform_stats[source]["sent"] += 1
            
            for platform, success in sync_msg.status.items():
                if success:
                    platform_stats[source]["success"] += 1
                else:
                    platform_stats[source]["failed"] += 1
        
        return {
            "total_syncs": total_syncs,
            "platform_stats": platform_stats,
            "active_rules": len([r for r in self.rules.values() if r.enabled]),
            "total_rules": len(self.rules)
        }
    
    def start(self) -> None:
        """启动同步管理器"""
        self._running = True
        logger.info("消息同步管理器已启动")
    
    def stop(self) -> None:
        """停止同步管理器"""
        self._running = False
        logger.info("消息同步管理器已停止")
    
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._running


# ============================================================================
# 便捷函数
# ============================================================================

def create_broadcast_rule(
    name: str,
    source_platform: str,
    target_platforms: List[str],
    user_mapping: Dict[str, Dict[str, str]]
) -> SyncRule:
    """
    创建广播规则
    
    Args:
        name: 规则名称
        source_platform: 源平台
        target_platforms: 目标平台列表
        user_mapping: 用户映射
        
    Returns:
        同步规则
    """
    return SyncRule(
        name=name,
        source_platforms={source_platform},
        target_platforms=set(target_platforms),
        mode=SyncMode.BROADCAST,
        user_mapping=user_mapping
    )


def create_mirror_rule(
    name: str,
    platforms: List[str],
    user_mapping: Dict[str, Dict[str, str]]
) -> SyncRule:
    """
    创建镜像规则（双向同步）
    
    Args:
        name: 规则名称
        platforms: 平台列表
        user_mapping: 用户映射
        
    Returns:
        同步规则
    """
    platform_set = set(platforms)
    return SyncRule(
        name=name,
        source_platforms=platform_set,
        target_platforms=platform_set,
        mode=SyncMode.MIRROR,
        user_mapping=user_mapping
    )


def create_forward_rule(
    name: str,
    source_platform: str,
    target_platform: str,
    user_mapping: Dict[str, Dict[str, str]],
    filters: Optional[Dict[str, Any]] = None
) -> SyncRule:
    """
    创建转发规则（单向）
    
    Args:
        name: 规则名称
        source_platform: 源平台
        target_platform: 目标平台
        user_mapping: 用户映射
        filters: 过滤器（可选）
        
    Returns:
        同步规则
    """
    return SyncRule(
        name=name,
        source_platforms={source_platform},
        target_platforms={target_platform},
        mode=SyncMode.FORWARD,
        user_mapping=user_mapping,
        filters=filters or {}
    )
