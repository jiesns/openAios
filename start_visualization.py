#!/usr/bin/env python
"""
启动知识图谱可视化服务器

提供知识图谱的 REST API 和可视化界面。
"""

import sys
import uvicorn
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

if __name__ == "__main__":
    print("=" * 70)
    print("🚀 启动知识图谱可视化服务器")
    print("=" * 70)
    print()
    print("📊 知识图谱 API: http://localhost:8000")
    print("🌐 可视化界面: http://localhost:8000/visualization")
    print()
    print("💡 按 Ctrl+C 停止服务器")
    print("=" * 70)
    print()
    
    # 启动 FastAPI 服务器
    uvicorn.run(
        "aios.knowledge_graph.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
