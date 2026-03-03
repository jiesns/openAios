"""
AIOS v2 导入测试

测试所有模块是否可以正常导入。
"""

import sys
from pathlib import Path

# 添加 src 目录到路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def test_imports():
    """测试所有模块导入"""
    
    results = []
    
    # 核心模块
    print("测试核心模块...")
    try:
        from aios.core import Config, load_config, get_event_loop, EventType
        results.append(("✅", "aios.core"))
    except Exception as e:
        results.append(("❌", f"aios.core: {e}"))
    
    # 数据库模块
    print("测试数据库模块...")
    try:
        from aios.db import DatabaseManager, SessionModel, AgentModel, MessageModel, TaskModel
        results.append(("✅", "aios.db"))
    except Exception as e:
        results.append(("❌", f"aios.db: {e}"))
    
    # Gateway 模块
    print("测试 Gateway 模块...")
    try:
        from aios.gateway import Gateway, MessageRouter, WebSocketServer
        results.append(("✅", "aios.gateway"))
    except Exception as e:
        results.append(("❌", f"aios.gateway: {e}"))
    
    # 代理模块
    print("测试代理模块...")
    try:
        from aios.agents import AgentPool, AgentLoop
        results.append(("✅", "aios.agents"))
    except Exception as e:
        results.append(("❌", f"aios.agents: {e}"))
    
    # LLM 模块
    print("测试 LLM 模块...")
    try:
        from aios.llm import LLMFactory, BaseLLMClient, Message, MessageRole
        results.append(("✅", "aios.llm"))
    except Exception as e:
        results.append(("❌", f"aios.llm: {e}"))
    
    # 记忆模块
    print("测试记忆模块...")
    try:
        from aios.memory import MemorySystem, BM25Index
        results.append(("✅", "aios.memory"))
    except Exception as e:
        results.append(("❌", f"aios.memory: {e}"))
    
    # 技能模块
    print("测试技能模块...")
    try:
        from aios.skills import SkillSystem
        results.append(("✅", "aios.skills"))
    except Exception as e:
        results.append(("❌", f"aios.skills: {e}"))
    
    # 工具模块
    print("测试工具模块...")
    try:
        from aios.tools import ToolPolicy
        results.append(("✅", "aios.tools"))
    except Exception as e:
        results.append(("❌", f"aios.tools: {e}"))
    
    # 任务模块
    print("测试任务模块...")
    try:
        from aios.tasks import TaskSystem
        results.append(("✅", "aios.tasks"))
    except Exception as e:
        results.append(("❌", f"aios.tasks: {e}"))
    
    # 心跳模块
    print("测试心跳模块...")
    try:
        from aios.heartbeat import HeartbeatSystem
        results.append(("✅", "aios.heartbeat"))
    except Exception as e:
        results.append(("❌", f"aios.heartbeat: {e}"))
    
    # 监控模块
    print("测试监控模块...")
    try:
        from aios.monitoring import MetricsCollector, setup_logging
        results.append(("✅", "aios.monitoring"))
    except Exception as e:
        results.append(("❌", f"aios.monitoring: {e}"))
    
    # CLI 模块
    print("测试 CLI 模块...")
    try:
        from aios.cli import cli
        results.append(("✅", "aios.cli"))
    except Exception as e:
        results.append(("❌", f"aios.cli: {e}"))
    
    # 打印结果
    print("\n" + "="*60)
    print("导入测试结果")
    print("="*60)
    
    for status, module in results:
        print(f"{status} {module}")
    
    # 统计
    success = sum(1 for s, _ in results if s == "✅")
    total = len(results)
    
    print("="*60)
    print(f"总计: {success}/{total} 模块导入成功")
    print("="*60)
    
    return success == total


if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
