"""测试浏览器自动化设置

此脚本检查浏览器自动化功能是否正确安装和配置。
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_playwright():
    """检查 Playwright 是否安装"""
    try:
        import playwright
        print("✅ Playwright 已安装")
        print(f"   版本: {playwright.__version__}")
        return True
    except ImportError:
        print("❌ Playwright 未安装")
        print("   请运行: pip install playwright")
        return False


def check_browsers():
    """检查浏览器是否安装"""
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browsers = []
            
            # 检查 Chromium
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                browsers.append("Chromium")
            except Exception:
                pass
            
            # 检查 Firefox
            try:
                browser = p.firefox.launch(headless=True)
                browser.close()
                browsers.append("Firefox")
            except Exception:
                pass
            
            # 检查 WebKit
            try:
                browser = p.webkit.launch(headless=True)
                browser.close()
                browsers.append("WebKit")
            except Exception:
                pass
            
            if browsers:
                print(f"✅ 浏览器已安装: {', '.join(browsers)}")
                return True
            else:
                print("❌ 未找到已安装的浏览器")
                print("   请运行: python -m playwright install")
                return False
                
    except Exception as e:
        print(f"❌ 检查浏览器时出错: {e}")
        return False


def check_modules():
    """检查模块是否可导入"""
    try:
        from aios.browser import (
            BrowserSession,
            BrowserSessionManager,
            SecurityManager
        )
        print("✅ 浏览器模块可导入")
        return True
    except ImportError as e:
        print(f"❌ 浏览器模块导入失败: {e}")
        return False


def check_skill():
    """检查技能是否可导入"""
    try:
        from bundled_skills.browser import browser_skill
        print("✅ 浏览器技能可导入")
        return True
    except ImportError as e:
        print(f"❌ 浏览器技能导入失败: {e}")
        return False


def main():
    """主函数"""
    print("=" * 70)
    print("  浏览器自动化设置检查")
    print("=" * 70)
    print()
    
    checks = [
        ("Playwright 安装", check_playwright),
        ("浏览器安装", check_browsers),
        ("模块导入", check_modules),
        ("技能导入", check_skill),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"检查 {name}...")
        result = check_func()
        results.append(result)
        print()
    
    print("=" * 70)
    if all(results):
        print("✅ 所有检查通过！浏览器自动化功能已就绪。")
        print()
        print("下一步:")
        print("  python examples/browser_basic.py")
    else:
        print("❌ 部分检查失败，请按照提示修复问题。")
        print()
        print("安装指南:")
        print("  1. pip install playwright")
        print("  2. python -m playwright install")
    print("=" * 70)
    
    return all(results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
