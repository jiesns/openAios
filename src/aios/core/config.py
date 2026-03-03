"""
AIOS v2 配置管理模块

提供统一的配置加载、验证和访问接口。
支持 YAML 配置文件和环境变量。
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import time


@dataclass
class GatewayConfig:
    """Gateway 配置"""
    host: str = "127.0.0.1"
    port: int = 18789
    max_connections: int = 100
    log_level: str = "INFO"
    
    def validate(self) -> None:
        """验证配置有效性"""
        if not (1024 <= self.port <= 65535):
            raise ValueError(f"端口号必须在 1024-65535 之间: {self.port}")
        if self.max_connections < 1:
            raise ValueError(f"最大连接数必须大于 0: {self.max_connections}")
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level.upper() not in valid_levels:
            raise ValueError(f"无效的日志级别: {self.log_level}")


@dataclass
class RoleConfig:
    """代理角色配置"""
    description: str
    default_skills: List[str] = field(default_factory=list)


@dataclass
class AgentsConfig:
    """代理系统配置"""
    max_concurrent: int = 10
    workspace_root: str = "./workspaces"
    roles: Dict[str, RoleConfig] = field(default_factory=dict)
    
    def validate(self) -> None:
        """验证配置有效性"""
        if self.max_concurrent < 1:
            raise ValueError(f"最大并发数必须大于 0: {self.max_concurrent}")
        
        # 验证必需的角色
        required_roles = ["architect", "coder", "researcher", "debugger", "tester"]
        for role in required_roles:
            if role not in self.roles:
                raise ValueError(f"缺少必需的角色配置: {role}")


@dataclass
class MemoryConfig:
    """记忆系统配置"""
    embedding_model: str = "text-embedding-3-small"
    vector_db_path: str = "./data/chroma"
    similarity_threshold: float = 0.7
    hybrid_search_weights: Dict[str, float] = field(default_factory=lambda: {
        "vector": 0.7,
        "bm25": 0.3
    })
    
    def validate(self) -> None:
        """验证配置有效性"""
        if not (0.0 <= self.similarity_threshold <= 1.0):
            raise ValueError(f"相似度阈值必须在 0-1 之间: {self.similarity_threshold}")
        
        # 验证混合搜索权重
        weights = self.hybrid_search_weights
        if "vector" not in weights or "bm25" not in weights:
            raise ValueError("混合搜索权重必须包含 vector 和 bm25")
        
        total_weight = weights["vector"] + weights["bm25"]
        if abs(total_weight - 1.0) > 0.01:
            raise ValueError(f"混合搜索权重之和必须为 1.0: {total_weight}")


@dataclass
class SkillsConfig:
    """技能系统配置"""
    workspace_path: str = "./workspaces/{agent_id}/skills"
    user_path: str = "~/.aios/skills"
    bundled_path: str = "./bundled_skills"
    hot_reload: bool = True
    
    def validate(self) -> None:
        """验证配置有效性"""
        # 验证路径模板
        if "{agent_id}" not in self.workspace_path:
            raise ValueError("workspace_path 必须包含 {agent_id} 占位符")


@dataclass
class ToolPolicyConfig:
    """工具策略配置"""
    permission_level: str
    allowed_operations: List[str] = field(default_factory=list)
    denied_operations: List[str] = field(default_factory=list)
    require_confirmation: bool = False
    sandbox_enabled: bool = True
    
    def validate(self) -> None:
        """验证配置有效性"""
        valid_levels = ["read_only", "safe_write", "elevated", "unrestricted"]
        if self.permission_level not in valid_levels:
            raise ValueError(f"无效的权限级别: {self.permission_level}")


@dataclass
class ToolPoliciesConfig:
    """工具策略集合配置"""
    default_permission: str = "read_only"
    policies: Dict[str, ToolPolicyConfig] = field(default_factory=dict)
    
    def validate(self) -> None:
        """验证配置有效性"""
        valid_levels = ["read_only", "safe_write", "elevated", "unrestricted"]
        if self.default_permission not in valid_levels:
            raise ValueError(f"无效的默认权限级别: {self.default_permission}")
        
        # 验证每个策略
        for name, policy in self.policies.items():
            policy.validate()


@dataclass
class HeartbeatConfig:
    """心跳系统配置"""
    enabled: bool = True
    interval: int = 1800  # 秒
    active_hours: Dict[str, str] = field(default_factory=lambda: {
        "start": "08:00",
        "end": "22:00"
    })
    checklist_file: str = "HEARTBEAT.md"
    
    def validate(self) -> None:
        """验证配置有效性"""
        if self.interval < 60:
            raise ValueError(f"心跳间隔必须至少 60 秒: {self.interval}")
        
        # 验证时间格式
        try:
            start_time = time.fromisoformat(self.active_hours["start"])
            end_time = time.fromisoformat(self.active_hours["end"])
            if start_time >= end_time:
                raise ValueError("开始时间必须早于结束时间")
        except (KeyError, ValueError) as e:
            raise ValueError(f"无效的活动时间配置: {e}")


@dataclass
class APIConfig:
    """API 配置"""
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    zhipu_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None
    qwen_api_key: Optional[str] = None
    rate_limit: int = 100  # 每分钟请求数
    
    def validate(self) -> None:
        """验证配置有效性"""
        # 至少需要一个 API 密钥
        keys = [
            self.openai_api_key,
            self.anthropic_api_key,
            self.zhipu_api_key,
            self.deepseek_api_key,
            self.qwen_api_key
        ]
        if not any(keys):
            raise ValueError("至少需要配置一个 LLM API 密钥")
        
        if self.rate_limit < 1:
            raise ValueError(f"速率限制必须大于 0: {self.rate_limit}")


@dataclass
class MonitoringConfig:
    """监控系统配置"""
    enable_prometheus: bool = True
    metrics_port: int = 9090
    log_file: str = "./logs/aios.log"
    log_rotation: str = "daily"
    log_retention: int = 7  # 天数
    
    def validate(self) -> None:
        """验证配置有效性"""
        if not (1024 <= self.metrics_port <= 65535):
            raise ValueError(f"指标端口必须在 1024-65535 之间: {self.metrics_port}")
        
        valid_rotations = ["daily", "weekly", "size"]
        if self.log_rotation not in valid_rotations:
            raise ValueError(f"无效的日志轮转策略: {self.log_rotation}")
        
        if self.log_retention < 1:
            raise ValueError(f"日志保留天数必须大于 0: {self.log_retention}")


@dataclass
class PersistenceConfig:
    """持久化配置"""
    db_path: str = "./data/aios.db"
    backup_interval: int = 3600  # 秒
    backup_retention: int = 24  # 备份数量
    
    def validate(self) -> None:
        """验证配置有效性"""
        if self.backup_interval < 60:
            raise ValueError(f"备份间隔必须至少 60 秒: {self.backup_interval}")
        
        if self.backup_retention < 1:
            raise ValueError(f"备份保留数量必须大于 0: {self.backup_retention}")


class Config:
    """
    AIOS v2 主配置类
    
    负责加载、验证和提供配置访问接口。
    支持从 YAML 文件和环境变量加载配置。
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置
        
        Args:
            config_path: 配置文件路径，默认为 config.yaml
        """
        self.config_path = config_path or "config.yaml"
        self._raw_config: Dict[str, Any] = {}
        
        # 各模块配置
        self.gateway = GatewayConfig()
        self.agents = AgentsConfig()
        self.memory = MemoryConfig()
        self.skills = SkillsConfig()
        self.tool_policy = ToolPoliciesConfig()
        self.heartbeat = HeartbeatConfig()
        self.api = APIConfig()
        self.monitoring = MonitoringConfig()
        self.persistence = PersistenceConfig()
        
        # 加载配置
        self._load()
    
    def _load(self) -> None:
        """加载配置文件"""
        config_file = Path(self.config_path)
        
        if not config_file.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")
        
        # 读取 YAML 配置
        with open(config_file, 'r', encoding='utf-8') as f:
            self._raw_config = yaml.safe_load(f) or {}
        
        # 解析各模块配置
        self._parse_gateway()
        self._parse_agents()
        self._parse_memory()
        self._parse_skills()
        self._parse_tool_policy()
        self._parse_heartbeat()
        self._parse_api()
        self._parse_monitoring()
        self._parse_persistence()
        
        # 验证配置
        self.validate()
    
    def _parse_gateway(self) -> None:
        """解析 Gateway 配置"""
        gateway_config = self._raw_config.get("gateway", {})
        self.gateway = GatewayConfig(
            host=gateway_config.get("host", "127.0.0.1"),
            port=gateway_config.get("port", 18789),
            max_connections=gateway_config.get("max_connections", 100),
            log_level=gateway_config.get("log_level", "INFO")
        )
    
    def _parse_agents(self) -> None:
        """解析代理配置"""
        agents_config = self._raw_config.get("agents", {})
        
        # 解析角色配置
        roles = {}
        roles_config = agents_config.get("roles", {})
        for role_name, role_data in roles_config.items():
            roles[role_name] = RoleConfig(
                description=role_data.get("description", ""),
                default_skills=role_data.get("default_skills", [])
            )
        
        self.agents = AgentsConfig(
            max_concurrent=agents_config.get("max_concurrent", 10),
            workspace_root=agents_config.get("workspace_root", "./workspaces"),
            roles=roles
        )
    
    def _parse_memory(self) -> None:
        """解析记忆配置"""
        memory_config = self._raw_config.get("memory", {})
        self.memory = MemoryConfig(
            embedding_model=memory_config.get("embedding_model", "text-embedding-3-small"),
            vector_db_path=memory_config.get("vector_db_path", "./data/chroma"),
            similarity_threshold=memory_config.get("similarity_threshold", 0.7),
            hybrid_search_weights=memory_config.get("hybrid_search_weights", {
                "vector": 0.7,
                "bm25": 0.3
            })
        )
    
    def _parse_skills(self) -> None:
        """解析技能配置"""
        skills_config = self._raw_config.get("skills", {})
        self.skills = SkillsConfig(
            workspace_path=skills_config.get("workspace_path", "./workspaces/{agent_id}/skills"),
            user_path=skills_config.get("user_path", "~/.aios/skills"),
            bundled_path=skills_config.get("bundled_path", "./bundled_skills"),
            hot_reload=skills_config.get("hot_reload", True)
        )
    
    def _parse_tool_policy(self) -> None:
        """解析工具策略配置"""
        tool_policy_config = self._raw_config.get("tool_policy", {})
        
        # 解析各工具策略
        policies = {}
        policies_config = tool_policy_config.get("policies", {})
        for tool_name, policy_data in policies_config.items():
            policies[tool_name] = ToolPolicyConfig(
                permission_level=policy_data.get("permission_level", "read_only"),
                allowed_operations=policy_data.get("allowed_operations", []),
                denied_operations=policy_data.get("denied_operations", []),
                require_confirmation=policy_data.get("require_confirmation", False),
                sandbox_enabled=policy_data.get("sandbox_enabled", True)
            )
        
        self.tool_policy = ToolPoliciesConfig(
            default_permission=tool_policy_config.get("default_permission", "read_only"),
            policies=policies
        )
    
    def _parse_heartbeat(self) -> None:
        """解析心跳配置"""
        heartbeat_config = self._raw_config.get("heartbeat", {})
        self.heartbeat = HeartbeatConfig(
            enabled=heartbeat_config.get("enabled", True),
            interval=heartbeat_config.get("interval", 1800),
            active_hours=heartbeat_config.get("active_hours", {
                "start": "08:00",
                "end": "22:00"
            }),
            checklist_file=heartbeat_config.get("checklist_file", "HEARTBEAT.md")
        )
    
    def _parse_api(self) -> None:
        """解析 API 配置"""
        api_config = self._raw_config.get("api", {})
        
        # 从环境变量或配置文件读取 API 密钥
        self.api = APIConfig(
            openai_api_key=self._get_api_key(api_config, "openai_api_key", "OPENAI_API_KEY"),
            anthropic_api_key=self._get_api_key(api_config, "anthropic_api_key", "ANTHROPIC_API_KEY"),
            zhipu_api_key=self._get_api_key(api_config, "zhipu_api_key", "ZHIPU_API_KEY"),
            deepseek_api_key=self._get_api_key(api_config, "deepseek_api_key", "DEEPSEEK_API_KEY"),
            qwen_api_key=self._get_api_key(api_config, "qwen_api_key", "QWEN_API_KEY"),
            rate_limit=api_config.get("rate_limit", 100)
        )
    
    def _get_api_key(self, config: Dict, config_key: str, env_key: str) -> Optional[str]:
        """
        获取 API 密钥，优先从环境变量读取
        
        Args:
            config: 配置字典
            config_key: 配置文件中的键名
            env_key: 环境变量名
            
        Returns:
            API 密钥或 None
        """
        # 优先从环境变量读取
        env_value = os.getenv(env_key)
        if env_value:
            return env_value
        
        # 从配置文件读取
        config_value = config.get(config_key)
        if config_value and isinstance(config_value, str):
            # 支持 ${ENV_VAR} 格式
            if config_value.startswith("${") and config_value.endswith("}"):
                env_name = config_value[2:-1]
                return os.getenv(env_name)
            return config_value
        
        return None
    
    def _parse_monitoring(self) -> None:
        """解析监控配置"""
        monitoring_config = self._raw_config.get("monitoring", {})
        self.monitoring = MonitoringConfig(
            enable_prometheus=monitoring_config.get("enable_prometheus", True),
            metrics_port=monitoring_config.get("metrics_port", 9090),
            log_file=monitoring_config.get("log_file", "./logs/aios.log"),
            log_rotation=monitoring_config.get("log_rotation", "daily"),
            log_retention=monitoring_config.get("log_retention", 7)
        )
    
    def _parse_persistence(self) -> None:
        """解析持久化配置"""
        persistence_config = self._raw_config.get("persistence", {})
        self.persistence = PersistenceConfig(
            db_path=persistence_config.get("db_path", "./data/aios.db"),
            backup_interval=persistence_config.get("backup_interval", 3600),
            backup_retention=persistence_config.get("backup_retention", 24)
        )
    
    def validate(self) -> None:
        """验证所有配置"""
        self.gateway.validate()
        self.agents.validate()
        self.memory.validate()
        self.skills.validate()
        self.tool_policy.validate()
        self.heartbeat.validate()
        self.api.validate()
        self.monitoring.validate()
        self.persistence.validate()
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取原始配置值
        
        Args:
            key: 配置键，支持点号分隔的路径，如 "gateway.port"
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split(".")
        value = self._raw_config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def reload(self) -> None:
        """重新加载配置"""
        self._load()
    
    def __repr__(self) -> str:
        return f"Config(path={self.config_path})"


# 全局配置实例
_config: Optional[Config] = None


def load_config(config_path: Optional[str] = None) -> Config:
    """
    加载全局配置
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置实例
    """
    global _config
    _config = Config(config_path)
    return _config


def get_config() -> Config:
    """
    获取全局配置实例
    
    Returns:
        配置实例
        
    Raises:
        RuntimeError: 如果配置未加载
    """
    if _config is None:
        raise RuntimeError("配置未加载，请先调用 load_config()")
    return _config
