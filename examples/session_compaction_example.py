"""
会话压缩与记忆刷新系统使用示例

演示如何使用 SessionCompaction 自动管理长对话。
"""

import asyncio
from aios.core.session_compaction import SessionCompaction, TokenCounter


async def basic_usage():
    """基本使用示例"""
    print("=" * 60)
    print("会话压缩 - 基本使用")
    print("=" * 60)
    
    # 创建压缩管理器
    compaction = SessionCompaction(
        threshold=1000,  # 低阈值用于演示
        reserve=200,
        model="gpt-4"
    )
    
    print(f"\n✓ 创建压缩管理器")
    print(f"  阈值: {compaction.threshold} tokens")
    print(f"  保留: {compaction.reserve} tokens")
    
    # 创建示例消息
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Hello, how are you?'},
        {'role': 'assistant', 'content': 'I am doing well, thank you! How can I help you today?'},
        {'role': 'user', 'content': 'Can you explain what Python is?'},
        {'role': 'assistant', 'content': 'Python is a high-level programming language...'},
        {'role': 'user', 'content': 'What about JavaScript?'},
        {'role': 'assistant', 'content': 'JavaScript is a programming language primarily used for web development...'},
    ]
    
    # 计算当前 token
    current_tokens = compaction.count_messages_tokens(messages)
    print(f"\n当前消息数: {len(messages)}")
    print(f"当前 tokens: {current_tokens}")
    
    # 检查并压缩
    print(f"\n检查是否需要压缩...")
    result = await compaction.check_and_compact(messages)
    
    print(f"  需要压缩: {result['should_compact']}")
    print(f"  已压缩: {result['compacted']}")
    
    if result['compacted']:
        comp_result = result['compaction_result']
        print(f"\n压缩结果:")
        print(f"  原始消息数: {comp_result['original_count']}")
        print(f"  原始 tokens: {comp_result['original_tokens']}")
        print(f"  压缩后消息数: {comp_result['compacted_count']}")
        print(f"  压缩后 tokens: {comp_result['compacted_tokens']}")
        print(f"  节省 tokens: {comp_result['tokens_saved']}")
        print(f"  策略: {comp_result['strategy']}")
    
    print("\n" + "=" * 60)
    print("✓ 基本使用示例完成")
    print("=" * 60)


async def token_counting():
    """Token 计数示例"""
    print("\n" + "=" * 60)
    print("会话压缩 - Token 计数")
    print("=" * 60)
    
    # 创建计数器
    counter = TokenCounter(model="gpt-4")
    print(f"\n✓ 创建 Token 计数器")
    
    # 计算文本 token
    texts = [
        "Hello, world!",
        "This is a longer sentence with more words.",
        "人工智能是未来的发展方向。"
    ]
    
    print(f"\n计算文本 tokens:")
    for text in texts:
        tokens = counter.count(text)
        print(f"  '{text[:30]}...' -> {tokens} tokens")
    
    # 添加消息并计数
    print(f"\n添加消息并计数:")
    messages = [
        {'role': 'user', 'content': 'Hello!'},
        {'role': 'assistant', 'content': 'Hi there! How can I help you?'},
        {'role': 'user', 'content': 'Tell me about AI.'},
    ]
    
    for msg in messages:
        tokens = counter.add_message(msg)
        print(f"  {msg['role']}: {tokens} tokens")
    
    print(f"\n总 tokens: {counter.get_total()}")
    print(f"每条消息 tokens: {counter.get_message_tokens()}")
    
    print("\n" + "=" * 60)
    print("✓ Token 计数示例完成")
    print("=" * 60)


async def custom_compaction():
    """自定义压缩策略示例"""
    print("\n" + "=" * 60)
    print("会话压缩 - 自定义策略")
    print("=" * 60)
    
    # 定义自定义压缩策略
    async def custom_strategy(messages, tokens_to_remove):
        """只保留最后 3 条消息"""
        print(f"\n[自定义策略] 需要删除 {tokens_to_remove} tokens")
        print(f"[自定义策略] 保留最后 3 条消息")
        return messages[-3:]
    
    # 创建压缩管理器
    compaction = SessionCompaction(
        threshold=500,
        reserve=100,
        compaction_callback=custom_strategy
    )
    
    print(f"\n✓ 创建压缩管理器（自定义策略）")
    
    # 创建消息
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Message 1'},
        {'role': 'assistant', 'content': 'Response 1'},
        {'role': 'user', 'content': 'Message 2'},
        {'role': 'assistant', 'content': 'Response 2'},
        {'role': 'user', 'content': 'Message 3'},
        {'role': 'assistant', 'content': 'Response 3'},
    ]
    
    print(f"\n原始消息数: {len(messages)}")
    
    # 压缩
    current_tokens = compaction.count_messages_tokens(messages)
    result = await compaction.compact_session(messages, current_tokens)
    
    print(f"\n压缩结果:")
    print(f"  策略: {result['strategy']}")
    print(f"  压缩后消息数: {result['compacted_count']}")
    
    print("\n" + "=" * 60)
    print("✓ 自定义策略示例完成")
    print("=" * 60)


async def memory_integration():
    """记忆刷新集成示例"""
    print("\n" + "=" * 60)
    print("会话压缩 - 记忆刷新")
    print("=" * 60)
    
    # 定义记忆回调
    memory_items = []
    
    async def memory_callback(messages):
        """保存重要消息到记忆"""
        print(f"\n[记忆刷新] 处理 {len(messages)} 条消息")
        
        items = []
        for msg in messages:
            # 简单规则：保存所有用户消息
            if msg['role'] == 'user':
                items.append(msg['content'])
                print(f"  保存: {msg['content'][:50]}...")
        
        memory_items.extend(items)
        return items
    
    # 创建压缩管理器
    compaction = SessionCompaction(
        threshold=500,
        reserve=100,
        memory_callback=memory_callback
    )
    
    print(f"\n✓ 创建压缩管理器（带记忆刷新）")
    
    # 创建消息
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'What is Python?'},
        {'role': 'assistant', 'content': 'Python is a programming language.'},
        {'role': 'user', 'content': 'What is JavaScript?'},
        {'role': 'assistant', 'content': 'JavaScript is used for web development.'},
    ]
    
    # 检查并压缩
    result = await compaction.check_and_compact(messages)
    
    if result['memory_flushed']:
        print(f"\n记忆刷新成功:")
        print(f"  保存了 {result['memory_result']['memory_items']} 个项目")
        print(f"\n保存的内容:")
        for item in memory_items:
            print(f"  - {item}")
    
    print("\n" + "=" * 60)
    print("✓ 记忆刷新示例完成")
    print("=" * 60)


async def statistics():
    """统计信息示例"""
    print("\n" + "=" * 60)
    print("会话压缩 - 统计信息")
    print("=" * 60)
    
    compaction = SessionCompaction(threshold=500, reserve=100)
    
    print(f"\n初始统计:")
    stats = compaction.get_stats()
    print(f"  阈值: {stats['threshold']}")
    print(f"  保留: {stats['reserve']}")
    print(f"  总压缩次数: {stats['total_compactions']}")
    print(f"  总节省 tokens: {stats['total_tokens_saved']}")
    
    # 执行几次压缩
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Message ' * 50},  # 长消息
        {'role': 'assistant', 'content': 'Response ' * 50},
    ]
    
    for i in range(3):
        current_tokens = compaction.count_messages_tokens(messages)
        await compaction.compact_session(messages, current_tokens)
        print(f"\n第 {i+1} 次压缩完成")
    
    # 查看统计
    print(f"\n最终统计:")
    stats = compaction.get_stats()
    print(f"  总压缩次数: {stats['total_compactions']}")
    print(f"  总节省 tokens: {stats['total_tokens_saved']}")
    print(f"  最后压缩时间: {stats['last_compaction']}")
    
    print("\n" + "=" * 60)
    print("✓ 统计信息示例完成")
    print("=" * 60)


async def agent_integration():
    """Agent 集成示例"""
    print("\n" + "=" * 60)
    print("会话压缩 - Agent 集成")
    print("=" * 60)
    
    class SimpleAgent:
        """简单的 Agent 示例"""
        
        def __init__(self):
            self.compaction = SessionCompaction(threshold=1000, reserve=200)
            self.messages = [
                {'role': 'system', 'content': 'You are a helpful assistant.'}
            ]
        
        async def chat(self, user_message):
            """处理用户消息"""
            # 添加用户消息
            self.messages.append({
                'role': 'user',
                'content': user_message
            })
            
            # 检查并压缩
            result = await self.compaction.check_and_compact(self.messages)
            
            if result['compacted']:
                print(f"  [压缩] 节省了 {result['compaction_result']['tokens_saved']} tokens")
                # 这里应该使用压缩后的消息，但为了演示简化处理
            
            # 模拟 LLM 响应
            response = f"收到消息: {user_message}"
            
            # 添加助手消息
            self.messages.append({
                'role': 'assistant',
                'content': response
            })
            
            return response
        
        def get_message_count(self):
            return len(self.messages)
    
    # 创建 Agent
    agent = SimpleAgent()
    print(f"\n✓ 创建 Agent")
    
    # 模拟对话
    print(f"\n模拟对话:")
    conversations = [
        "Hello!",
        "What is AI?",
        "Tell me more.",
        "How does it work?",
        "Give me examples.",
    ]
    
    for msg in conversations:
        response = await agent.chat(msg)
        print(f"  用户: {msg}")
        print(f"  助手: {response}")
        print(f"  消息数: {agent.get_message_count()}")
    
    print("\n" + "=" * 60)
    print("✓ Agent 集成示例完成")
    print("=" * 60)


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("会话压缩与记忆刷新 - 完整示例")
    print("=" * 60)
    
    # 运行所有示例
    await basic_usage()
    await token_counting()
    await custom_compaction()
    await memory_integration()
    await statistics()
    await agent_integration()
    
    print("\n" + "=" * 60)
    print("✓ 所有示例完成")
    print("=" * 60)
    print("\n提示:")
    print("  1. 使用 SessionCompaction 自动管理长对话")
    print("  2. 使用 TokenCounter 监控 token 使用")
    print("  3. 自定义压缩策略以满足特定需求")
    print("  4. 集成记忆刷新以保存重要信息")
    print("=" * 60)


if __name__ == '__main__':
    asyncio.run(main())
