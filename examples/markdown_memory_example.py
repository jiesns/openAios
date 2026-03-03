"""
Markdown 记忆层使用示例

演示如何使用 MarkdownMemory 管理透明、可编辑的记忆。
"""

import asyncio
from pathlib import Path
from aios.memory.markdown_memory import MarkdownMemory


async def basic_usage():
    """基本使用示例"""
    print("=" * 60)
    print("Markdown 记忆层 - 基本使用")
    print("=" * 60)
    
    # 创建记忆管理器
    workspace = Path("./workspace_demo")
    memory = MarkdownMemory(workspace)
    
    print(f"\n✓ 创建记忆管理器")
    print(f"  工作空间: {workspace}")
    print(f"  长期记忆: {memory.memory_file}")
    print(f"  每日日志: {memory.daily_dir}")
    
    # 追加到今天的日志
    print("\n1. 追加到今天的日志...")
    await memory.append_daily(
        "用户询问了关于 Python 异步编程的问题",
        "对话记录"
    )
    await memory.append_daily(
        "学习了 asyncio 的基本概念",
        "学习内容"
    )
    print("  ✓ 已追加 2 条记录")
    
    # 更新长期记忆
    print("\n2. 更新长期记忆...")
    await memory.update_long_term(
        "用户偏好使用 Python 3.11+\n喜欢详细的代码注释",
        "偏好设置"
    )
    await memory.update_long_term(
        "Python asyncio 是用于编写并发代码的库",
        "学到的知识"
    )
    print("  ✓ 已更新长期记忆")
    
    # 加载最近的记忆
    print("\n3. 加载最近的记忆（今天+昨天）...")
    recent = await memory.load_recent(days=2)
    print(f"  ✓ 加载了 {len(recent)} 字符的记忆内容")
    print(f"\n--- 记忆内容预览 ---")
    print(recent[:500] + "..." if len(recent) > 500 else recent)
    
    # 搜索记忆
    print("\n4. 搜索记忆...")
    results = await memory.search("Python")
    print(f"  ✓ 找到 {len(results)} 个匹配结果")
    for i, result in enumerate(results[:3], 1):
        print(f"\n  结果 {i}:")
        print("  " + result.replace("\n", "\n  "))
    
    # 获取统计信息
    print("\n5. 获取统计信息...")
    stats = await memory.get_stats()
    print(f"  长期记忆大小: {stats['long_term_size']} 字节")
    print(f"  每日日志数量: {stats['daily_logs_count']} 个")
    print(f"  总大小: {stats['total_size']} 字节")
    
    print("\n" + "=" * 60)
    print("✓ 基本使用示例完成")
    print("=" * 60)


async def conversation_tracking():
    """对话跟踪示例"""
    print("\n" + "=" * 60)
    print("Markdown 记忆层 - 对话跟踪")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    memory = MarkdownMemory(workspace)
    
    # 模拟一系列对话
    conversations = [
        ("用户: 如何使用 asyncio?", "对话记录"),
        ("助手: asyncio 是 Python 的异步编程库...", "对话记录"),
        ("用户: 能给个例子吗?", "对话记录"),
        ("助手: 当然，这是一个简单的例子...", "对话记录"),
    ]
    
    print("\n追加对话记录...")
    for i, (content, section) in enumerate(conversations, 1):
        await memory.append_daily(content, section)
        print(f"  {i}. {content[:50]}...")
    
    print(f"\n✓ 已追加 {len(conversations)} 条对话记录")
    
    # 记录重要事件
    print("\n记录重要事件...")
    await memory.append_daily(
        "用户对 asyncio 示例表示满意",
        "重要事件"
    )
    print("  ✓ 已记录重要事件")
    
    print("\n" + "=" * 60)
    print("✓ 对话跟踪示例完成")
    print("=" * 60)


async def knowledge_accumulation():
    """知识积累示例"""
    print("\n" + "=" * 60)
    print("Markdown 记忆层 - 知识积累")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    memory = MarkdownMemory(workspace)
    
    # 积累知识
    knowledge_items = [
        ("Python asyncio 基础", "asyncio 提供了编写异步代码的工具"),
        ("async/await 语法", "async def 定义协程，await 等待协程完成"),
        ("事件循环", "asyncio.run() 运行事件循环"),
    ]
    
    print("\n积累知识到长期记忆...")
    for title, content in knowledge_items:
        full_content = f"### {title}\n\n{content}"
        await memory.update_long_term(full_content, "学到的知识")
        print(f"  ✓ {title}")
    
    # 更新用户偏好
    print("\n更新用户偏好...")
    preferences = """
- 编程语言: Python 3.11+
- 代码风格: 详细注释
- 学习方式: 理论 + 实践
- 响应风格: 简洁明了
"""
    await memory.update_long_term(preferences, "偏好设置")
    print("  ✓ 已更新用户偏好")
    
    # 添加待办事项
    print("\n添加待办事项...")
    todos = """
- [ ] 深入学习 asyncio 高级特性
- [ ] 实践异步 Web 爬虫
- [ ] 了解 asyncio 性能优化
"""
    await memory.update_long_term(todos, "待办事项")
    print("  ✓ 已添加待办事项")
    
    print("\n" + "=" * 60)
    print("✓ 知识积累示例完成")
    print("=" * 60)


async def memory_search():
    """记忆搜索示例"""
    print("\n" + "=" * 60)
    print("Markdown 记忆层 - 记忆搜索")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    memory = MarkdownMemory(workspace)
    
    # 搜索不同的关键词
    queries = ["asyncio", "Python", "用户", "学习"]
    
    print("\n执行搜索...")
    for query in queries:
        results = await memory.search(query)
        print(f"\n关键词 '{query}': 找到 {len(results)} 个结果")
        
        if results:
            print(f"  第一个结果:")
            preview = results[0][:200].replace("\n", "\n  ")
            print(f"  {preview}...")
    
    print("\n" + "=" * 60)
    print("✓ 记忆搜索示例完成")
    print("=" * 60)


async def file_inspection():
    """文件检查示例"""
    print("\n" + "=" * 60)
    print("Markdown 记忆层 - 文件检查")
    print("=" * 60)
    
    workspace = Path("./workspace_demo")
    memory = MarkdownMemory(workspace)
    
    print("\n记忆文件位置:")
    print(f"  长期记忆: {memory.memory_file}")
    print(f"  每日日志目录: {memory.daily_dir}")
    
    # 检查文件是否存在
    print("\n文件状态:")
    print(f"  MEMORY.md: {'✓ 存在' if memory.memory_file.exists() else '✗ 不存在'}")
    
    if memory.daily_dir.exists():
        daily_files = list(memory.daily_dir.glob("*.md"))
        print(f"  每日日志: {len(daily_files)} 个文件")
        for f in daily_files:
            print(f"    - {f.name}")
    
    # 显示文件内容
    print("\n长期记忆内容:")
    if memory.memory_file.exists():
        content = memory.memory_file.read_text(encoding='utf-8')
        print("  " + content[:300].replace("\n", "\n  ") + "...")
    
    print("\n" + "=" * 60)
    print("提示: 你可以直接编辑这些 Markdown 文件！")
    print("=" * 60)


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("Markdown 记忆层 - 完整示例")
    print("=" * 60)
    
    # 运行所有示例
    await basic_usage()
    await conversation_tracking()
    await knowledge_accumulation()
    await memory_search()
    await file_inspection()
    
    print("\n" + "=" * 60)
    print("✓ 所有示例完成")
    print("=" * 60)
    print("\n提示:")
    print("  1. 查看 ./workspace_demo/MEMORY.md 了解长期记忆")
    print("  2. 查看 ./workspace_demo/memory/*.md 了解每日日志")
    print("  3. 你可以直接编辑这些文件，系统会读取你的修改")
    print("=" * 60)


if __name__ == '__main__':
    asyncio.run(main())
