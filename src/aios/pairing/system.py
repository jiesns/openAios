"""配对系统核心"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .code_generator import PairingCodeGenerator
from .models import PairingRequest
from .request_store import PairingRequestStore
from .whitelist import WhitelistManager

logger = logging.getLogger(__name__)


class PairingSystem:
    """配对系统核心类
    
    负责配对请求的生命周期管理。
    """
    
    def __init__(
        self,
        storage_path: Path,
        default_policy: str = "pairing",
        code_expiry_hours: int = 24
    ):
        """初始化配对系统
        
        Args:
            storage_path: 存储目录路径
            default_policy: 默认配对策略 (pairing/open/closed)
            code_expiry_hours: 配对码有效期（小时）
        """
        self.storage_path = Path(storage_path)
        self.default_policy = default_policy
        self.code_expiry_hours = code_expiry_hours
        
        # 初始化存储管理器
        self.whitelist_manager = WhitelistManager(
            self.storage_path / "whitelist.json"
        )
        self.request_store = PairingRequestStore(
            self.storage_path / "pairing_requests.json"
        )
        
        # 内存缓存
        self._whitelist: Dict[str, List[str]] = {}
        self._requests: Dict[str, Dict] = {}
        self._policies: Dict[str, str] = {}
        
        # 锁
        self._lock = asyncio.Lock()
        
        # 初始化标志
        self._initialized = False
    
    async def initialize(self) -> None:
        """初始化系统，加载数据"""
        if self._initialized:
            return
        
        async with self._lock:
            # 加载白名单
            self._whitelist = await self.whitelist_manager.load()
            
            # 加载配对请求
            self._requests = await self.request_store.load()
            
            # 加载策略配置
            policy_file = self.storage_path / "policies.json"
            if policy_file.exists():
                try:
                    with open(policy_file, 'r', encoding='utf-8') as f:
                        self._policies = json.load(f)
                except Exception as e:
                    logger.error(f"Failed to load policies: {e}")
                    self._policies = {}
            
            self._initialized = True
            logger.info("Pairing system initialized")
    
    async def check_access(
        self,
        user_id: str,
        channel: str
    ) -> Tuple[bool, Optional[str]]:
        """检查用户访问权限
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            
        Returns:
            (是否允许访问, 配对码或None)
        """
        await self.initialize()
        
        policy = self.get_policy(channel)
        
        # Open 模式：所有用户都可以访问
        if policy == "open":
            return (True, None)
        
        # 检查白名单
        is_whitelisted = self.whitelist_manager.is_whitelisted(
            user_id, channel, self._whitelist
        )
        
        if is_whitelisted:
            return (True, None)
        
        # Closed 模式：只允许白名单用户
        if policy == "closed":
            return (False, None)
        
        # Pairing 模式：检查是否有待审批的配对请求
        result = self.request_store.find_by_user(user_id, channel, self._requests)
        if result:
            code, _ = result
            return (False, code)
        
        return (False, None)
    
    async def create_pairing_request(
        self,
        user_id: str,
        channel: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """创建配对请求
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            metadata: 额外元数据
            
        Returns:
            配对码
        """
        await self.initialize()
        
        async with self._lock:
            # 检查是否已有配对请求
            result = self.request_store.find_by_user(user_id, channel, self._requests)
            if result:
                code, _ = result
                logger.info(f"User {user_id} already has pairing request {code}")
                return code
            
            # 生成唯一配对码
            existing_codes = set(self._requests.keys())
            code = PairingCodeGenerator.generate_unique(existing_codes)
            
            # 创建配对请求
            created_at = datetime.now()
            self._requests = self.request_store.add_request(
                code=code,
                user_id=user_id,
                channel=channel,
                created_at=created_at,
                metadata=metadata or {},
                requests=self._requests
            )
            
            # 持久化保存
            await self.request_store.save(self._requests)
            
            # 审计日志
            logger.info(
                f"Created pairing request: code={code}, user={user_id}, "
                f"channel={channel}, timestamp={created_at.isoformat()}"
            )
            
            return code
    
    async def approve_pairing(
        self,
        code_or_user: str,
        channel: Optional[str] = None,
        operator: str = "system"
    ) -> bool:
        """批准配对请求
        
        Args:
            code_or_user: 配对码或用户 ID
            channel: 通道名称（使用用户 ID 时必需）
            operator: 操作者标识
            
        Returns:
            是否成功
        """
        await self.initialize()
        
        async with self._lock:
            # 查找配对请求
            request_data = None
            code = None
            
            # 尝试作为配对码查找
            request_data = self.request_store.find_by_code(code_or_user, self._requests)
            if request_data:
                code = code_or_user
            elif channel:
                # 尝试作为用户 ID 查找
                result = self.request_store.find_by_user(
                    code_or_user, channel, self._requests
                )
                if result:
                    code, request_data = result
            
            if not request_data or not code:
                logger.warning(f"Pairing request not found: {code_or_user}")
                return False
            
            user_id = request_data["user_id"]
            req_channel = request_data["channel"]
            
            # 添加到白名单
            self._whitelist = self.whitelist_manager.add_user(
                user_id, req_channel, self._whitelist
            )
            
            # 删除配对请求
            self._requests = self.request_store.remove_request(code, self._requests)
            
            # 持久化保存
            await self.whitelist_manager.save(self._whitelist)
            await self.request_store.save(self._requests)
            
            # 审计日志
            logger.info(
                f"Approved pairing: code={code}, user={user_id}, "
                f"channel={req_channel}, operator={operator}, "
                f"timestamp={datetime.now().isoformat()}"
            )
            
            return True
    
    async def reject_pairing(
        self,
        code_or_user: str,
        channel: Optional[str] = None,
        operator: str = "system"
    ) -> bool:
        """拒绝配对请求
        
        Args:
            code_or_user: 配对码或用户 ID
            channel: 通道名称（使用用户 ID 时必需）
            operator: 操作者标识
            
        Returns:
            是否成功
        """
        await self.initialize()
        
        async with self._lock:
            # 查找配对请求
            request_data = None
            code = None
            
            # 尝试作为配对码查找
            request_data = self.request_store.find_by_code(code_or_user, self._requests)
            if request_data:
                code = code_or_user
            elif channel:
                # 尝试作为用户 ID 查找
                result = self.request_store.find_by_user(
                    code_or_user, channel, self._requests
                )
                if result:
                    code, request_data = result
            
            if not request_data or not code:
                logger.warning(f"Pairing request not found: {code_or_user}")
                return False
            
            user_id = request_data["user_id"]
            req_channel = request_data["channel"]
            
            # 删除配对请求
            self._requests = self.request_store.remove_request(code, self._requests)
            
            # 持久化保存
            await self.request_store.save(self._requests)
            
            # 审计日志
            logger.info(
                f"Rejected pairing: code={code}, user={user_id}, "
                f"channel={req_channel}, operator={operator}, "
                f"timestamp={datetime.now().isoformat()}"
            )
            
            return True
    
    async def list_pending_requests(
        self,
        channel: Optional[str] = None
    ) -> List[Dict]:
        """列出待审批请求
        
        Args:
            channel: 通道名称（可选，用于过滤）
            
        Returns:
            配对请求列表
        """
        await self.initialize()
        
        requests = []
        for code, data in self._requests.items():
            if channel and data["channel"] != channel:
                continue
            
            requests.append({
                "code": code,
                "user_id": data["user_id"],
                "channel": data["channel"],
                "created_at": data["created_at"],
                "metadata": data.get("metadata", {})
            })
        
        # 按创建时间排序
        requests.sort(key=lambda x: x["created_at"])
        
        return requests
    
    async def remove_from_whitelist(
        self,
        user_id: str,
        channel: str,
        operator: str = "system"
    ) -> bool:
        """从白名单移除用户
        
        Args:
            user_id: 用户 ID
            channel: 通道名称
            operator: 操作者标识
            
        Returns:
            是否成功
        """
        await self.initialize()
        
        async with self._lock:
            # 检查用户是否在白名单中
            if not self.whitelist_manager.is_whitelisted(
                user_id, channel, self._whitelist
            ):
                logger.warning(
                    f"User {user_id} not in whitelist for channel {channel}"
                )
                return False
            
            # 从白名单移除
            self._whitelist = self.whitelist_manager.remove_user(
                user_id, channel, self._whitelist
            )
            
            # 持久化保存
            await self.whitelist_manager.save(self._whitelist)
            
            # 审计日志
            logger.info(
                f"Removed from whitelist: user={user_id}, channel={channel}, "
                f"operator={operator}, timestamp={datetime.now().isoformat()}"
            )
            
            return True
    
    def get_policy(self, channel: str) -> str:
        """获取通道配对策略
        
        Args:
            channel: 通道名称
            
        Returns:
            策略名称 (pairing/open/closed)
        """
        return self._policies.get(channel, self.default_policy)
    
    def set_policy(
        self,
        channel: str,
        policy: str,
        operator: str = "system"
    ) -> bool:
        """设置通道配对策略
        
        Args:
            channel: 通道名称
            policy: 策略名称 (pairing/open/closed)
            operator: 操作者标识
            
        Returns:
            是否成功
        """
        if policy not in ["pairing", "open", "closed"]:
            raise ValueError(f"Invalid policy: {policy}")
        
        old_policy = self._policies.get(channel, self.default_policy)
        self._policies[channel] = policy
        
        # 持久化保存
        policy_file = self.storage_path / "policies.json"
        try:
            policy_file.parent.mkdir(parents=True, exist_ok=True)
            with open(policy_file, 'w', encoding='utf-8') as f:
                json.dump(self._policies, f, indent=2)
            
            # 审计日志
            logger.info(
                f"Policy changed: channel={channel}, old={old_policy}, "
                f"new={policy}, operator={operator}, "
                f"timestamp={datetime.now().isoformat()}"
            )
            
            return True
        except Exception as e:
            logger.error(f"Failed to save policy: {e}")
            return False
    
    async def cleanup_expired_requests(self) -> int:
        """清理过期的配对请求
        
        Returns:
            清理的请求数量
        """
        await self.initialize()
        
        async with self._lock:
            old_count = len(self._requests)
            self._requests = self.request_store.cleanup_expired(
                self._requests, self.code_expiry_hours
            )
            new_count = len(self._requests)
            
            if old_count != new_count:
                await self.request_store.save(self._requests)
            
            return old_count - new_count
