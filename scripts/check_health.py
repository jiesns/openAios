#!/usr/bin/env python3
"""
AIOS v2 健康检查脚本

检查系统的健康状态，包括配置、依赖、服务等。
"""

import sys
import importlib
from pathlib import Path


def check_python_version():
    """检查 Python 版本"""
    print("检查 Python 版本...")
    version = sys.version_info
    
    if version >= (3, 11):
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (需要 3.11+)")
        return False


def check_dependencies():
    """检查依赖"""
    print("\n检查依赖...")
    
    required = [
        "websockets",
        "yaml",
        "sqlalchemy",
        "aiosqlite",
        "click",
        "rich",
        "prometheus_client"
    ]
    
    all_ok = True
    
    for module in required:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} (未安装)")
            all_ok = False
    
    return all_ok


def check_modules():
    """检查 AIOS 模块"""
    print("\n检查 AIOS 模块...")
    
    modules = [
        "aios.core",
        "aios.db",
        "aios.gateway",
        "aios.agents",
        "aios.llm",
        "aios.memory",
        "aios.skills",
        "aios.tools",
        "aios.tasks",
        "aios.heartbeat",
        "aios.monitoring",
        "aios.cli"
    ]
    
    all_ok = True
    
    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except Exception as e:
            print(f"❌ {module}: {e}")
            all_ok = False
    
    return all_ok


def check_config():
    """检查配置文件"""
    print("\n检查配置文件...")
    
    config_file = Path("config.yaml")
    example_file = Path("config.example.yaml")
    
    if config_file.exists():
        print(f"✅ config.yaml 存在")
        return True
    elif example_file.exists():
        print(f"⚠️  config.yaml 不存在，但找到 config.example.yaml")
        print(f"   运行: cp config.example.yaml config.yaml")
        return False
    else:
        print(f"❌ 找不到配置文件")
        return False


def check_directories():
    """检查必要的目录"""
    print("\n检查目录...")
    
    directories = ["logs", "data", "workspace", "bundled_skills"]
    all_ok = True
    
    for directory in directories:
        dir_path = Path(directory)
        if dir_path.exists():
            print(f"✅ {directory}/")
        else:
            print(f"⚠️  {directory}/ (不存在)")
            all_ok = False
    
    return all_ok


def main():
    """主函数"""
    print("🏥 AIOS v2 健康检查")
    print("="*60)
    
    checks = [
        ("Python 版本", check_python_version),
        ("依赖包", check_dependencies),
        ("AIOS 模块", check_modules),
        ("配置文件", check_config),
        ("目录结构", check_directories)
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} 检查失败: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "="*60)
    print("健康检查总结")
    print("="*60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:<20} {status}")
    
    all_passed = all(result for _, result in results)
    
    print("="*60)
    
    if all_passed:
        print("🎉 所有检查通过！系统健康。")
        return 0
    else:
        print("⚠️  部分检查失败，请修复后重试。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
