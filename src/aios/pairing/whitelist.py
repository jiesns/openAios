"""白名单管理器"""

import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)


class WhitelistManager:
    """白名单管理器
    
    管理白名单的持久化和查询。
    """
    
    def __init__(self, storage_file: Path):
        """初始化白名单管理器
        
        Args:
            storage_file: 白名单存储文件路径
        """
        self.storage_file = storage_file
        self._lock = asyncio.Lock()
    
    async def load(self) -> Dict[str, List[str]]:
        """从文件加载白名单
        
        Returns:
            白名单字典，键为通道名称，值为用户 ID 列表
        """
        async with self._lock:
            if not self.storage_file.exists():
                logger.info(f"Whitelist file not found, creating new: {self.storage_file}")
                return {}
            
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded whitelist from {self.storage_file}")
                return data
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse whitelist file: {e}")
                # 备份损坏的文件
                backup_file = self.storage_file.with_suffix('.json.backup')
                self.storage_file.rename(backup_file)
                logger.info(f"Backed up corrupted file to {backup_file}")
                return {}
            except Exception as e:
                logger.error(f"Failed to load whitelist: {e}")
                return {}
    
    async def save(self, whitelist: Dict[str, List[str]]) -> bool:
        """保存白名单到文件
        
        使用原子写入（写临时文件后重命名）。
        
        Args:
            whitelist: 白名单字典
            
        Returns:
            是否成功
        """
        async with self._lock:
            try:
                # 确保目录存在
                self.storage_file.parent.mkdir(parents=True, exist_ok=True)
                
                # 写入临时文件
                temp_file = self.storage_file.with_suffix('.json.tmp')
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(whitelist, f, indent=2, ensure_ascii=False)
                
                # 原子重命名
                temp_file.replace(self.storage_file)
                logger.info(f"Saved whitelist to {self.storage_file}")
                return True
            except Exception as e:
                logger.error(f"Failed to save whitelist: {e}")
                return False
    
    def is_whitelisted(
        self,
        user_id: str,
        channel: str,
        whitelist: Dict[str, List[str]]
    ) -> bool:
        """检查用户是否在白名单中
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            whitelist: 白名单字典
            
        Returns:
            是否在白名单中
        """
        return user_id in whitelist.get(channel, [])
    
    def add_user(
        self,
        user_id: str,
        channel: str,
        whitelist: Dict[str, List[str]]
    ) -> Dict[str, List[str]]:
        """添加用户到白名单
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            whitelist: 白名单字典
            
        Returns:
            更新后的白名单字典
        """
        if channel not in whitelist:
            whitelist[channel] = []
        
        if user_id not in whitelist[channel]:
            whitelist[channel].append(user_id)
            logger.info(f"Added user {user_id} to whitelist for channel {channel}")
        
        return whitelist
    
    def remove_user(
        self,
        user_id: str,
        channel: str,
        whitelist: Dict[str, List[str]]
    ) -> Dict[str, List[str]]:
        """从白名单移除用户
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            whitelist: 白名单字典
            
        Returns:
            更新后的白名单字典
        """
        if channel in whitelist and user_id in whitelist[channel]:
            whitelist[channel].remove(user_id)
            logger.info(f"Removed user {user_id} from whitelist for channel {channel}")
        
        return whitelist
