"""
AIOS v2 多代理协同工作流示例

演示如何使用多个代理协同完成复杂任务：
1. 架构师设计系统
2. 编码者实现代码
3. 测试员编写测试
4. 调试器修复问题
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.core import Config, SessionManager
from aios.agents import AgentPool


async def main():
    """主函数"""
    
    print("🎯 多代理协同工作流示例\n")
    
    # 1. 加载配置
    config = Config.from_file("config.yaml")
    
    # 2. 创建会话管理器和代理池
    session_mgr = SessionManager(config)
    agent_pool = AgentPool(config)
    
    # 任务：设计并实现一个简单的用户认证系统
    task = "设计并实现一个简单的用户认证系统，包括注册、登录和密码重置功能"
    
    try:
        # 步骤 1: 架构师设计系统
        print("=" * 60)
        print("步骤 1: 架构师设计系统")
        print("=" * 60)
        
        architect_session = await session_mgr.create_session(
            user_id="demo_user",
            agent_role="architect"
        )
        
        design_prompt = f"""
任务: {task}

请提供：
1. 系统架构设计
2. 数据模型设计
3. API 接口设计
4. 安全考虑

请用简洁的方式回答。
"""
        
        print(f"\n📝 发送给架构师: {design_prompt[:100]}...")
        design_response = await session_mgr.send_message(
            session_id=architect_session,
            content=design_prompt
        )
        
        print(f"\n🏗️  架构师的设计:")
        print(design_response.get("content", "无响应")[:500])
        print("...\n")
        
        # 步骤 2: 编码者实现代码
        print("=" * 60)
        print("步骤 2: 编码者实现代码")
        print("=" * 60)
        
        coder_session = await session_mgr.create_session(
            user_id="demo_user",
            agent_role="coder"
        )
        
        code_prompt = f"""
根据以下架构设计实现代码:

{design_response.get("content", "")}

请实现：
1. User 数据模型
2. 注册功能
3. 登录功能
4. 密码重置功能

使用 Python 和 SQLAlchemy。请提供完整的代码。
"""
        
        print(f"\n📝 发送给编码者...")
        code_response = await session_mgr.send_message(
            session_id=coder_session,
            content=code_prompt
        )
        
        print(f"\n💻 编码者的实现:")
        print(code_response.get("content", "无响应")[:500])
        print("...\n")
        
        # 步骤 3: 测试员编写测试
        print("=" * 60)
        print("步骤 3: 测试员编写测试")
        print("=" * 60)
        
        tester_session = await session_mgr.create_session(
            user_id="demo_user",
            agent_role="tester"
        )
        
        test_prompt = f"""
为以下代码编写单元测试:

{code_response.get("content", "")}

请使用 pytest 编写测试，包括：
1. 注册功能测试
2. 登录功能测试
3. 密码重置测试
4. 边界情况测试
"""
        
        print(f"\n📝 发送给测试员...")
        test_response = await session_mgr.send_message(
            session_id=tester_session,
            content=test_prompt
        )
        
        print(f"\n🧪 测试员的测试:")
        print(test_response.get("content", "无响应")[:500])
        print("...\n")
        
        # 步骤 4: 调试器审查代码
        print("=" * 60)
        print("步骤 4: 调试器审查代码")
        print("=" * 60)
        
        debugger_session = await session_mgr.create_session(
            user_id="demo_user",
            agent_role="debugger"
        )
        
        debug_prompt = f"""
审查以下代码，找出潜在的问题和改进点:

{code_response.get("content", "")}

请检查：
1. 安全问题
2. 性能问题
3. 代码质量
4. 最佳实践
"""
        
        print(f"\n📝 发送给调试器...")
        debug_response = await session_mgr.send_message(
            session_id=debugger_session,
            content=debug_prompt
        )
        
        print(f"\n🔍 调试器的审查:")
        print(debug_response.get("content", "无响应")[:500])
        print("...\n")
        
        # 总结
        print("=" * 60)
        print("工作流总结")
        print("=" * 60)
        print(f"""
✅ 架构师完成了系统设计
✅ 编码者实现了代码
✅ 测试员编写了测试
✅ 调试器审查了代码

多代理协同工作流完成！
""")
        
        # 清理会话
        await session_mgr.close_session(architect_session)
        await session_mgr.close_session(coder_session)
        await session_mgr.close_session(tester_session)
        await session_mgr.close_session(debugger_session)
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n✨ 示例完成!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
