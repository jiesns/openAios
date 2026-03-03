"""测试浏览器模块（不需要 Playwright）

此脚本测试浏览器模块的基本功能，不需要安装 Playwright。
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """测试模块导入"""
    print("测试模块导入...")
    
    try:
        from aios.browser import (
            BrowserSession,
            BrowserSessionManager,
            SecurityManager,
            BrowserError,
            ElementNotFoundError,
            NavigationError,
            SecurityError,
            TimeoutError,
        )
        print("✅ 所有模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False


def test_security_manager():
    """测试安全管理器"""
    print("\n测试安全管理器...")
    
    try:
        from aios.browser import SecurityManager, SecurityError
        
        # 创建安全管理器
        security = SecurityManager(
            url_whitelist=["*.example.com", "https://trusted.com"],
            enable_whitelist=True
        )
        
        # 测试白名单匹配
        try:
            security.check_url("https://example.com")
            print("✅ 白名单匹配成功")
        except SecurityError:
            print("❌ 白名单匹配失败")
            return False
        
        # 测试通配符
        try:
            security.check_url("https://sub.example.com")
            print("✅ 通配符匹配成功")
        except SecurityError:
            print("❌ 通配符匹配失败")
            return False
        
        # 测试黑名单
        try:
            security.check_url("https://evil.com")
            print("❌ 应该拒绝不在白名单的 URL")
            return False
        except SecurityError:
            print("✅ 正确拒绝不在白名单的 URL")
        
        # 测试添加到白名单
        security.add_to_whitelist("github.com")
        try:
            security.check_url("https://github.com")
            print("✅ 动态添加白名单成功")
        except SecurityError:
            print("❌ 动态添加白名单失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 安全管理器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_exceptions():
    """测试异常类"""
    print("\n测试异常类...")
    
    try:
        from aios.browser import (
            BrowserError,
            ElementNotFoundError,
            NavigationError,
            SecurityError,
            TimeoutError,
        )
        
        # 测试异常继承
        assert issubclass(ElementNotFoundError, BrowserError)
        assert issubclass(NavigationError, BrowserError)
        assert issubclass(SecurityError, BrowserError)
        assert issubclass(TimeoutError, BrowserError)
        
        # 测试异常创建
        error = ElementNotFoundError("Element not found")
        assert str(error) == "Element not found"
        
        print("✅ 异常类测试成功")
        return True
        
    except Exception as e:
        print(f"❌ 异常类测试失败: {e}")
        return False


def test_session_manager_init():
    """测试会话管理器初始化"""
    print("\n测试会话管理器初始化...")
    
    try:
        from aios.browser import BrowserSessionManager
        
        # 创建会话管理器（不初始化 Playwright）
        manager = BrowserSessionManager(
            browser_type="chromium",
            headless=True,
            max_sessions=3,
            idle_timeout=300
        )
        
        # 检查属性
        assert manager.browser_type == "chromium"
        assert manager.headless == True
        assert manager.max_sessions == 3
        assert manager.idle_timeout == 300
        
        print("✅ 会话管理器初始化成功")
        return True
        
    except Exception as e:
        print(f"❌ 会话管理器初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("=" * 70)
    print("  浏览器模块测试（不需要 Playwright）")
    print("=" * 70)
    print()
    
    tests = [
        ("模块导入", test_imports),
        ("安全管理器", test_security_manager),
        ("异常类", test_exceptions),
        ("会话管理器初始化", test_session_manager_init),
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append(result)
    
    print()
    print("=" * 70)
    if all(results):
        print(f"✅ 所有测试通过！({len(results)}/{len(results)})")
        print()
        print("浏览器模块已正确安装。")
        print()
        print("下一步:")
        print("  1. 安装 Playwright: pip install playwright")
        print("  2. 下载浏览器: python -m playwright install")
        print("  3. 运行完整测试: python examples/test_browser_setup.py")
    else:
        passed = sum(results)
        print(f"❌ 部分测试失败 ({passed}/{len(results)})")
    print("=" * 70)
    
    return all(results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
