"""配对系统数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict


@dataclass
class PairingRequest:
    """配对请求数据类"""
    
    code: str
    """配对码"""
    
    user_id: str
    """用户 ID"""
    
    channel: str
    """通道名称"""
    
    created_at: datetime
    """创建时间"""
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    """额外元数据"""
    
    def is_expired(self, expiry_hours: int) -> bool:
        """检查是否过期
        
        Args:
            expiry_hours: 有效期（小时）
            
        Returns:
            是否过期
        """
        elapsed_hours = (datetime.now() - self.created_at).total_seconds() / 3600
        return elapsed_hours > expiry_hours
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典
        
        Returns:
            字典表示
        """
        return {
            "code": self.code,
            "user_id": self.user_id,
            "channel": self.channel,
            "created_at": self.created_at.isoformat(),
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PairingRequest":
        """从字典创建实例
        
        Args:
            data: 字典数据
            
        Returns:
            PairingRequest 实例
        """
        return cls(
            code=data["code"],
            user_id=data["user_id"],
            channel=data["channel"],
            created_at=datetime.fromisoformat(data["created_at"]),
            metadata=data.get("metadata", {})
        )
