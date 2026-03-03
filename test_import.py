#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试导入模块
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("Testing imports...")

try:
    from aios.monitoring import (
        MetricsCollector,
        MonitoringManager,
        AlertManager,
        HealthChecker,
        setup_logging,
        PerformanceMonitor
    )
    print("✓ All monitoring modules imported successfully")
except Exception as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

try:
    from aios.adapters import AdapterManager
    print("✓ Adapter modules imported successfully")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

try:
    from aios.knowledge_graph import KnowledgeGraphManager
    print("✓ Knowledge graph modules imported successfully")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

print("\n✓ All imports successful!")
print("\nAIOS v1.0.0 is ready to use!")
