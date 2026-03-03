"""
AIOS v2 基础使用示例

演示如何使用 AIOS v2 的核心功能：
- 启动 Gateway
- 创建代理
- 发送消息
- 使用技能
"""

import asyncio
import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.core import Config
from aios.gateway import Gateway
from aios.agents import AgentPool
from aios.skills import SkillSystem


async def main():
    """主函数"""
    
    # 1. 加载配置
    print("📋 加载配置...")
    config = Config.from_file("config.yaml")
    
    # 2. 启动 Gateway
    print("🚀 启动 Gateway...")
    gateway = Gateway(config)
    await gateway.start()
    print(f"✅ Gateway 已启动: {config.gateway.host}:{config.gateway.port}")
    
    try:
        # 3. 创建代理池
        print("\n👥 创建代理池...")
        agent_pool = AgentPool(config)
        
        # 4. 创建编码者代理
        print("🤖 创建编码者代理...")
        agent_id = await agent_pool.create_agent(
            role="coder",
            llm_provider="openai",
            llm_model="gpt-4"
        )
        print(f"✅ 代理已创建: {agent_id}")
        
        # 5. 初始化技能系统
        print("\n🛠️  初始化技能系统...")
        skills = SkillSystem(
            agent_id=agent_id,
            bundled_path="./bundled_skills"
        )
        await skills.initialize()
        
        # 列出可用技能
        skill_list = skills.list_skills()
        print(f"✅ 已加载 {len(skill_list)} 个技能:")
        for skill in skill_list:
            print(f"   - {skill['name']}: {skill['description']}")
        
        # 6. 执行文件系统技能
        print("\n📁 执行文件系统技能...")
        result = await skills.execute_skill(
            skill_id=f"{agent_id}_file_system",
            operation="list",
            path="."
        )
        
        if result["success"]:
            print("✅ 技能执行成功:")
            files = result["files"][:5]  # 只显示前 5 个
            for file in files:
                print(f"   - {file['name']} ({file['type']})")
        else:
            print(f"❌ 技能执行失败: {result['error']}")
        
        # 7. 执行代码分析技能
        print("\n🔍 执行代码分析技能...")
        code = """
def hello(name):
    print(f"Hello, {name}!")
    
hello("World")
"""
        
        result = await skills.execute_skill(
            skill_id=f"{agent_id}_code_analysis",
            operation="check_syntax",
            code=code,
            language="python"
        )
        
        if result["success"]:
            print("✅ 代码语法检查通过")
            if result.get("issues"):
                print("⚠️  发现问题:")
                for issue in result["issues"]:
                    print(f"   - {issue}")
        else:
            print(f"❌ 代码检查失败: {result['error']}")
        
        # 8. 获取代理统计
        print("\n📊 代理统计:")
        stats = agent_pool.get_stats()
        print(f"   - 活跃代理: {stats['active_agents']}")
        print(f"   - 总代理数: {stats['total_agents']}")
        
        # 9. 清理
        print("\n🧹 清理资源...")
        await agent_pool.destroy_agent(agent_id)
        print("✅ 代理已销毁")
        
    finally:
        # 10. 停止 Gateway
        print("\n🛑 停止 Gateway...")
        await gateway.stop()
        print("✅ Gateway 已停止")
    
    print("\n✨ 示例完成!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
