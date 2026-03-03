"""
AIOS Heartbeat Module

提供主动心跳和唤醒功能。
"""

from .proactive_heartbeat import ProactiveHeartbeat, HeartbeatManager

__all__ = ['ProactiveHeartbeat', 'HeartbeatManager']
