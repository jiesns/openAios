"""浏览器基础操作示例"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from bundled_skills.browser import browser_skill


async def main():
    """基础操作示例"""
    print("=" * 70)
    print("  浏览器基础操作示例")
    print("=" * 70)
    
    try:
        # 1. 导航到网页
        print("\n1. 导航到 Example.com...")
        result = await browser_skill.navigate(
            url="https://example.com",
            wait_until="load"
        )
        print(f"✅ 页面标题: {result['data']['title']}")
        print(f"   URL: {result['data']['url']}")
        
        # 2. 获取页面文本
        print("\n2. 获取页面标题文本...")
        result = await browser_skill.get_text(selector="h1")
        print(f"✅ 标题文本: {result['data']['text']}")
        
        # 3. 执行 JavaScript
        print("\n3. 执行 JavaScript 获取页面信息...")
        result = await browser_skill.evaluate("""
            () => {
                return {
                    title: document.title,
                    links: document.querySelectorAll('a').length,
                    paragraphs: document.querySelectorAll('p').length
                };
            }
        """)
        info = result['data']['result']
        print(f"✅ 页面信息:")
        print(f"   标题: {info['title']}")
        print(f"   链接数: {info['links']}")
        print(f"   段落数: {info['paragraphs']}")
        
        # 4. 截图
        print("\n4. 生成截图...")
        result = await browser_skill.screenshot(
            path="data/screenshots/example.png",
            full_page=True
        )
        print(f"✅ 截图已保存: {result['data']['path']}")
        
        # 5. 生成 PDF
        print("\n5. 生成 PDF...")
        result = await browser_skill.pdf(
            path="data/screenshots/example.pdf",
            format="A4"
        )
        print(f"✅ PDF 已保存: {result['data']['path']}")
        
        # 6. 获取统计信息
        print("\n6. 获取会话统计...")
        stats = await browser_skill.get_stats()
        print(f"✅ 活动会话数: {stats['total_sessions']}")
        print(f"   浏览器类型: {stats['browser_type']}")
        print(f"   无头模式: {stats['headless']}")
        
        print("\n" + "=" * 70)
        print("  示例完成！")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 关闭浏览器
        print("\n关闭浏览器...")
        await browser_skill.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
