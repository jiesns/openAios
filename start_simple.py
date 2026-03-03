#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AIOS v1.0.0 Simple Startup Script
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("="*70)
print("AIOS v1.0.0 - AI Operating System")
print("="*70)
print()

# Test imports
print("[1/4] Testing imports...")
try:
    from aios.monitoring import MetricsCollector, MonitoringManager
    from aios.adapters import AdapterManager
    from aios.knowledge_graph import KnowledgeGraphManager
    print("      All modules imported successfully")
except Exception as e:
    print(f"      ERROR: {e}")
    sys.exit(1)

print()
print("[2/4] System information:")
print(f"      Version: 1.0.0")
print(f"      Python: {sys.version.split()[0]}")
print(f"      Platform: {sys.platform}")

print()
print("[3/4] Available features:")
print("      - Knowledge Graph System")
print("      - Multi-platform Chat (6+ platforms)")
print("      - Enterprise Monitoring")
print("      - Cross-platform Message Sync")
print("      - LLM Integration")

print()
print("[4/4] Quick start:")
print("      - Full system: python start.py")
print("      - Knowledge Graph: http://localhost:8000/visualization")
print("      - API Docs: http://localhost:8000/docs")

print()
print("="*70)
print("AIOS v1.0.0 is ready!")
print("="*70)
