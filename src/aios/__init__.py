"""
AIOS v2 - AI Operating System

一个模块化的 AI 代理操作系统。
"""

__version__ = "2.0.0"

# 核心模块
from . import core
from . import db
from . import gateway

# 代理和任务
from . import agents
from . import tasks

# LLM 和记忆
from . import llm
from . import memory

# 技能和工具
from . import skills
from . import tools

# 监控和心跳
from . import monitoring
from . import heartbeat

# CLI
from . import cli

__all__ = [
    "core",
    "db",
    "gateway",
    "agents",
    "tasks",
    "llm",
    "memory",
    "skills",
    "tools",
    "monitoring",
    "heartbeat",
    "cli",
]
