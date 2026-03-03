#!/usr/bin/env python3
"""
AIOS v2 开发环境设置脚本

快速设置开发环境，包括依赖安装、配置初始化等。
"""

import os
import sys
import subprocess
from pathlib import Path


def print_step(step: str):
    """打印步骤信息"""
    print(f"\n{'='*60}")
    print(f"  {step}")
    print(f"{'='*60}\n")


def run_command(cmd: str, description: str):
    """运行命令"""
    print(f"执行: {description}")
    print(f"命令: {cmd}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} 成功")
        if result.stdout:
            print(result.stdout)
    else:
        print(f"❌ {description} 失败")
        if result.stderr:
            print(result.stderr)
        return False
    
    return True


def main():
    """主函数"""
    print("🚀 AIOS v2 开发环境设置")
    print("="*60)
    
    # 检查 Python 版本
    print_step("1. 检查 Python 版本")
    python_version = sys.version_info
    print(f"Python 版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 11):
        print("❌ 需要 Python 3.11 或更高版本")
        sys.exit(1)
    
    print("✅ Python 版本符合要求")
    
    # 安装依赖
    print_step("2. 安装项目依赖")
    
    if not run_command("pip install -e .", "安装 AIOS v2"):
        print("⚠️  依赖安装失败，请手动检查")
    
    # 创建配置文件
    print_step("3. 创建配置文件")
    
    config_file = Path("config.yaml")
    example_config = Path("config.example.yaml")
    
    if config_file.exists():
        print("⚠️  config.yaml 已存在，跳过创建")
    elif example_config.exists():
        import shutil
        shutil.copy(example_config, config_file)
        print("✅ 已从 config.example.yaml 创建 config.yaml")
        print("⚠️  请编辑 config.yaml 添加你的 API 密钥")
    else:
        print("❌ 找不到 config.example.yaml")
    
    # 创建必要的目录
    print_step("4. 创建必要的目录")
    
    directories = ["logs", "data", "workspace"]
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        else:
            print(f"⚠️  目录已存在: {directory}")
    
    # 运行测试
    print_step("5. 运行测试验证")
    
    if run_command("python run_all_tests.py", "运行所有测试"):
        print("✅ 所有测试通过")
    else:
        print("⚠️  部分测试失败，请检查")
    
    # 完成
    print_step("✅ 开发环境设置完成")
    
    print("\n下一步:")
    print("1. 编辑 config.yaml 添加你的 API 密钥")
    print("2. 运行 'aios validate' 验证配置")
    print("3. 运行 'aios start' 启动系统")
    print("\n查看文档: docs/user-guide.md")
    print("查看示例: examples/")
    print("\n祝你使用愉快！🎉")


if __name__ == "__main__":
    main()
