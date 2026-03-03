"""
AIOS v2 代理池

管理代理的生命周期和资源分配。
"""

import asyncio
import logging
import uuid
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


logger = logging.getLogger(__name__)


class AgentState(Enum):
    """代理状态"""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    STOPPED = "stopped"


@dataclass
class Agent:
    """代理数据类"""
    id: str
    role: str
    state: AgentState
    session_id: Optional[str] = None
    workspace_path: Optional[Path] = None
    config: Optional[Dict] = None
    
    def __post_init__(self):
        """初始化后处理"""
        if isinstance(self.workspace_path, str):
            self.workspace_path = Path(self.workspace_path)


class AgentPool:
    """
    代理池
    
    管理代理的创建、分配、回收和销毁。
    """
    
    def __init__(self, max_concurrent: int = 10, workspace_root: str = "./workspaces"):
        """
        初始化代理池
        
        Args:
            max_concurrent: 最大并发代理数
            workspace_root: 工作空间根目录
        """
        self.max_concurrent = max_concurrent
        self.workspace_root = Path(workspace_root)
        
        self._agents: Dict[str, Agent] = {}
        self._role_agents: Dict[str, Set[str]] = {}  # role -> agent_ids
        self._session_agents: Dict[str, str] = {}  # session_id -> agent_id
        self._lock = asyncio.Lock()
        
        # 确保工作空间目录存在
        self.workspace_root.mkdir(parents=True, exist_ok=True)
    
    async def create_agent(
        self,
        role: str,
        session_id: Optional[str] = None,
        config: Optional[Dict] = None
    ) -> Agent:
        """
        创建新代理
        
        Args:
            role: 代理角色
            session_id: 会话 ID（可选）
            config: 代理配置（可选）
            
        Returns:
            代理对象
            
        Raises:
            RuntimeError: 如果达到最大并发数
        """
        async with self._lock:
            if len(self._agents) >= self.max_concurrent:
                raise RuntimeError(f"达到最大并发代理数: {self.max_concurrent}")
            
            # 生成代理 ID
            agent_id = str(uuid.uuid4())
            
            # 创建工作空间
            workspace_path = self.workspace_root / agent_id
            workspace_path.mkdir(parents=True, exist_ok=True)
            
            # 创建代理
            agent = Agent(
                id=agent_id,
                role=role,
                state=AgentState.IDLE,
                session_id=session_id,
                workspace_path=workspace_path,
                config=config or {}
            )
            
            # 注册代理
            self._agents[agent_id] = agent
            
            if role not in self._role_agents:
                self._role_agents[role] = set()
            self._role_agents[role].add(agent_id)
            
            if session_id:
                self._session_agents[session_id] = agent_id
            
            logger.info(f"创建代理: {agent_id} (role={role}, session={session_id})")
            
            return agent
    
    async def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        获取代理
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            代理对象或 None
        """
        return self._agents.get(agent_id)
    
    async def get_agent_by_session(self, session_id: str) -> Optional[Agent]:
        """
        根据会话 ID 获取代理
        
        Args:
            session_id: 会话 ID
            
        Returns:
            代理对象或 None
        """
        agent_id = self._session_agents.get(session_id)
        if agent_id:
            return self._agents.get(agent_id)
        return None
    
    async def get_agents_by_role(self, role: str) -> List[Agent]:
        """
        获取指定角色的所有代理
        
        Args:
            role: 代理角色
            
        Returns:
            代理列表
        """
        agent_ids = self._role_agents.get(role, set())
        return [self._agents[aid] for aid in agent_ids if aid in self._agents]
    
    async def update_agent_state(self, agent_id: str, state: AgentState) -> bool:
        """
        更新代理状态
        
        Args:
            agent_id: 代理 ID
            state: 新状态
            
        Returns:
            是否成功
        """
        agent = self._agents.get(agent_id)
        if agent:
            agent.state = state
            logger.debug(f"更新代理状态: {agent_id} -> {state.value}")
            return True
        return False
    
    async def assign_session(self, agent_id: str, session_id: str) -> bool:
        """
        分配会话给代理
        
        Args:
            agent_id: 代理 ID
            session_id: 会话 ID
            
        Returns:
            是否成功
        """
        agent = self._agents.get(agent_id)
        if agent and agent.state == AgentState.IDLE:
            agent.session_id = session_id
            agent.state = AgentState.BUSY
            self._session_agents[session_id] = agent_id
            logger.info(f"分配会话: agent={agent_id}, session={session_id}")
            return True
        return False
    
    async def release_session(self, agent_id: str) -> bool:
        """
        释放代理的会话
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            是否成功
        """
        agent = self._agents.get(agent_id)
        if agent and agent.session_id:
            session_id = agent.session_id
            agent.session_id = None
            agent.state = AgentState.IDLE
            self._session_agents.pop(session_id, None)
            logger.info(f"释放会话: agent={agent_id}, session={session_id}")
            return True
        return False
    
    async def destroy_agent(self, agent_id: str) -> bool:
        """
        销毁代理
        
        Args:
            agent_id: 代理 ID
            
        Returns:
            是否成功
        """
        async with self._lock:
            agent = self._agents.get(agent_id)
            if not agent:
                return False
            
            # 释放会话
            if agent.session_id:
                self._session_agents.pop(agent.session_id, None)
            
            # 从角色映射中移除
            if agent.role in self._role_agents:
                self._role_agents[agent.role].discard(agent_id)
            
            # 移除代理
            del self._agents[agent_id]
            
            logger.info(f"销毁代理: {agent_id}")
            
            return True
    
    async def get_idle_agent(self, role: Optional[str] = None) -> Optional[Agent]:
        """
        获取空闲代理
        
        Args:
            role: 代理角色（可选）
            
        Returns:
            空闲代理或 None
        """
        for agent in self._agents.values():
            if agent.state == AgentState.IDLE:
                if role is None or agent.role == role:
                    return agent
        return None
    
    def get_stats(self) -> Dict:
        """
        获取代理池统计信息
        
        Returns:
            统计信息字典
        """
        states = {}
        for agent in self._agents.values():
            state = agent.state.value
            states[state] = states.get(state, 0) + 1
        
        return {
            "total": len(self._agents),
            "max_concurrent": self.max_concurrent,
            "states": states,
            "roles": {role: len(agents) for role, agents in self._role_agents.items()}
        }
    
    async def cleanup(self) -> None:
        """清理所有代理"""
        agent_ids = list(self._agents.keys())
        for agent_id in agent_ids:
            await self.destroy_agent(agent_id)
        
        logger.info("代理池已清理")
    
    def __repr__(self) -> str:
        return f"AgentPool(total={len(self._agents)}, max={self.max_concurrent})"
