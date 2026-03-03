"""配对请求存储"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

from .models import PairingRequest

logger = logging.getLogger(__name__)


class PairingRequestStore:
    """配对请求存储
    
    管理配对请求的持久化。
    """
    
    def __init__(self, storage_file: Path):
        """初始化存储
        
        Args:
            storage_file: 存储文件路径
        """
        self.storage_file = storage_file
        self._lock = asyncio.Lock()
    
    async def load(self) -> Dict[str, Dict]:
        """加载配对请求
        
        Returns:
            配对请求字典，键为配对码
        """
        async with self._lock:
            if not self.storage_file.exists():
                logger.info(f"Request store file not found, creating new: {self.storage_file}")
                return {}
            
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded {len(data)} pairing requests from {self.storage_file}")
                return data
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse request store file: {e}")
                # 备份损坏的文件
                backup_file = self.storage_file.with_suffix('.json.backup')
                self.storage_file.rename(backup_file)
                logger.info(f"Backed up corrupted file to {backup_file}")
                return {}
            except Exception as e:
                logger.error(f"Failed to load request store: {e}")
                return {}
    
    async def save(self, requests: Dict[str, Dict]) -> bool:
        """保存配对请求
        
        Args:
            requests: 配对请求字典
            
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
                    json.dump(requests, f, indent=2, ensure_ascii=False)
                
                # 原子重命名
                temp_file.replace(self.storage_file)
                logger.info(f"Saved {len(requests)} pairing requests to {self.storage_file}")
                return True
            except Exception as e:
                logger.error(f"Failed to save request store: {e}")
                return False
    
    def add_request(
        self,
        code: str,
        user_id: str,
        channel: str,
        created_at: datetime,
        metadata: Dict,
        requests: Dict[str, Dict]
    ) -> Dict[str, Dict]:
        """添加配对请求
        
        Args:
            code: 配对码
            user_id: 用户 ID
            channel: 通道名称
            created_at: 创建时间
            metadata: 元数据
            requests: 配对请求字典
            
        Returns:
            更新后的配对请求字典
        """
        requests[code] = {
            "user_id": user_id,
            "channel": channel,
            "created_at": created_at.isoformat(),
            "metadata": metadata
        }
        logger.info(f"Added pairing request {code} for user {user_id} on channel {channel}")
        return requests
    
    def remove_request(
        self,
        code: str,
        requests: Dict[str, Dict]
    ) -> Dict[str, Dict]:
        """移除配对请求
        
        Args:
            code: 配对码
            requests: 配对请求字典
            
        Returns:
            更新后的配对请求字典
        """
        if code in requests:
            del requests[code]
            logger.info(f"Removed pairing request {code}")
        return requests
    
    def find_by_code(
        self,
        code: str,
        requests: Dict[str, Dict]
    ) -> Optional[Dict]:
        """通过配对码查找请求
        
        Args:
            code: 配对码
            requests: 配对请求字典
            
        Returns:
            配对请求数据，如果不存在则返回 None
        """
        return requests.get(code)
    
    def find_by_user(
        self,
        user_id: str,
        channel: str,
        requests: Dict[str, Dict]
    ) -> Optional[Tuple[str, Dict]]:
        """通过用户 ID 查找请求
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            requests: 配对请求字典
            
        Returns:
            (配对码, 配对请求数据) 元组，如果不存在则返回 None
        """
        for code, data in requests.items():
            if data["user_id"] == user_id and data["channel"] == channel:
                return (code, data)
        return None
    
    def cleanup_expired(
        self,
        requests: Dict[str, Dict],
        expiry_hours: int
    ) -> Dict[str, Dict]:
        """清理过期请求
        
        Args:
            requests: 配对请求字典
            expiry_hours: 有效期（小时）
            
        Returns:
            清理后的配对请求字典
        """
        now = datetime.now()
        expired_codes = []
        
        for code, data in requests.items():
            created_at = datetime.fromisoformat(data["created_at"])
            elapsed_hours = (now - created_at).total_seconds() / 3600
            if elapsed_hours > expiry_hours:
                expired_codes.append(code)
        
        for code in expired_codes:
            del requests[code]
            logger.info(f"Cleaned up expired pairing request {code}")
        
        if expired_codes:
            logger.info(f"Cleaned up {len(expired_codes)} expired pairing requests")
        
        return requests
