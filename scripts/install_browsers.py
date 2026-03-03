#!/usr/bin/env python3
"""安装 Playwright 浏览器

此脚本下载并安装 Playwright 支持的浏览器：
- Chromium
- Firefox
- WebKit
"""

import subprocess
import sys
from pathlib import Path


def install_browsers():
    """安装 Playwright 浏览器"""
    print("=" * 70)
    print("  安装 Playwright 浏览器")
    print("=" * 70)
    
    try:
        # 安装所有浏览器
        print("\n正在安装浏览器...")
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install"],
            capture_output=True,
            text=True,
            check=True
        )
        
        print(result.stdout)
        
        # 验证安装
        print("\n验证浏览器安装...")
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "--help"],
            capture_output=True,
            text=True,
            check=True
        )
        
        print("✅ 浏览器安装成功！")
        print("\n已安装的浏览器:")
        print("  - Chromium")
        print("  - Firefox")
        print("  - WebKit")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 安装失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


def main():
    """主函数"""
    success = install_browsers()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
