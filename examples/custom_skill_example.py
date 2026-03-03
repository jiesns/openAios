"""
AIOS v2 自定义技能开发示例

演示如何开发和使用自定义技能
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.core import Config
from aios.skills import SkillSystem


# 示例：创建一个简单的计算器技能
CALCULATOR_SKILL = '''
"""计算器技能"""

METADATA = {
    "name": "calculator",
    "version": "1.0.0",
    "description": "简单的计算器技能",
    "author": "Demo",
    "operations": ["add", "subtract", "multiply", "divide"]
}

async def skill(operation: str, **kwargs):
    """计算器技能主函数"""
    
    if operation == "add":
        a = kwargs.get("a", 0)
        b = kwargs.get("b", 0)
        return {"success": True, "result": a + b}
        
    elif operation == "subtract":
        a = kwargs.get("a", 0)
        b = kwargs.get("b", 0)
        return {"success": True, "result": a - b}
        
    elif operation == "multiply":
        a = kwargs.get("a", 1)
        b = kwargs.get("b", 1)
        return {"success": True, "result": a * b}
        
    elif operation == "divide":
        a = kwargs.get("a", 0)
        b = kwargs.get("b", 1)
        if b == 0:
            return {"success": False, "error": "除数不能为零"}
        return {"success": True, "result": a / b}
        
    return {"success": False, "error": f"未知操作: {operation}"}
'''


async def main():
    """主函数"""
    
    print("🎯 自定义技能开发示例\n")
    
    # 1. 创建自定义技能目录
    custom_skills_dir = Path("./custom_skills/calculator")
    custom_skills_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. 写入技能代码
    skill_file = custom_skills_dir / "calculator.py"
    skill_file.write_text(CALCULATOR_SKILL)
    print(f"✅ 创建技能文件: {skill_file}")
    
    # 3. 创建技能文档
    skill_doc = custom_skills_dir / "SKILL.md"
    skill_doc.write_text("""# Calculator Skill

## 描述
简单的计算器技能

## 功能
- add: 加法
- subtract: 减法
- multiply: 乘法
- divide: 除法
""")
    print(f"✅ 创建技能文档: {skill_doc}")
    
    # 4. 加载配置
    config = Config.from_file("config.yaml")
    
    # 5. 初始化技能系统
    print("\n🛠️  初始化技能系统...")
    skills = SkillSystem(
        agent_id="demo_agent",
        bundled_path="./bundled_skills",
        custom_path="./custom_skills"
    )
    await skills.initialize()
    
    # 6. 测试计算器技能
    print("\n🧮 测试计算器技能:")
    
    # 加法
    result = await skills.execute_skill(
        skill_id="demo_agent_calculator",
        operation="add",
        a=10,
        b=5
    )
    print(f"   10 + 5 = {result['result']}")
    
    # 减法
    result = await skills.execute_skill(
        skill_id="demo_agent_calculator",
        operation="subtract",
        a=10,
        b=5
    )
    print(f"   10 - 5 = {result['result']}")
    
    # 乘法
    result = await skills.execute_skill(
        skill_id="demo_agent_calculator",
        operation="multiply",
        a=10,
        b=5
    )
    print(f"   10 × 5 = {result['result']}")
    
    # 除法
    result = await skills.execute_skill(
        skill_id="demo_agent_calculator",
        operation="divide",
        a=10,
        b=5
    )
    print(f"   10 ÷ 5 = {result['result']}")
    
    # 除零错误
    result = await skills.execute_skill(
        skill_id="demo_agent_calculator",
        operation="divide",
        a=10,
        b=0
    )
    print(f"   10 ÷ 0 = {result.get('error', 'Error')}")
    
    print("\n✨ 示例完成!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
