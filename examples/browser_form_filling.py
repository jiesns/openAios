"""浏览器表单填写示例"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from bundled_skills.browser import browser_skill


async def main():
    """表单填写示例"""
    print("=" * 70)
    print("  浏览器表单填写示例")
    print("=" * 70)
    
    try:
        # 使用 httpbin.org 的表单测试页面
        print("\n1. 导航到表单页面...")
        result = await browser_skill.navigate(
            url="https://httpbin.org/forms/post"
        )
        print(f"✅ 已打开: {result['data']['title']}")
        
        # 填写表单
        print("\n2. 填写表单字段...")
        
        # 客户名称
        await browser_skill.fill(
            selector="input[name='custname']",
            text="Alice Smith"
        )
        print("✅ 已填写: 客户名称")
        
        # 电话
        await browser_skill.fill(
            selector="input[name='custtel']",
            text="555-1234"
        )
        print("✅ 已填写: 电话")
        
        # 邮箱
        await browser_skill.fill(
            selector="input[name='custemail']",
            text="alice@example.com"
        )
        print("✅ 已填写: 邮箱")
        
        # 披萨大小（单选按钮）
        await browser_skill.click(selector="input[value='medium']")
        print("✅ 已选择: 中号披萨")
        
        # 配料（复选框）
        await browser_skill.click(selector="input[value='bacon']")
        await browser_skill.click(selector="input[value='cheese']")
        print("✅ 已选择: 培根和奶酪")
        
        # 截图表单
        print("\n3. 截图已填写的表单...")
        await browser_skill.screenshot(
            path="data/screenshots/form_filled.png",
            full_page=True
        )
        print("✅ 截图已保存")
        
        # 提交表单
        print("\n4. 提交表单...")
        await browser_skill.click(selector="button[type='submit']")
        
        # 等待响应页面加载
        await asyncio.sleep(2)
        
        # 获取响应
        result = await browser_skill.evaluate("""
            () => {
                const pre = document.querySelector('pre');
                return pre ? pre.textContent : 'No response';
            }
        """)
        
        print("\n✅ 表单提交成功！")
        print(f"响应预览: {result['data']['result'][:200]}...")
        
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
