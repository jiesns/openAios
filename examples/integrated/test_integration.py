"""测试综合示例

这个脚本测试浏览器自动化和知识图谱的集成是否正常工作。
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


async def test_browser_module():
    """测试浏览器模块"""
    print("测试浏览器模块...")
    
    try:
        from bundled_skills.browser import browser_skill
        print("✅ 浏览器模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 浏览器模块导入失败: {e}")
        return False


async def test_knowledge_graph_module():
    """测试知识图谱模块"""
    print("\n测试知识图谱模块...")
    
    try:
        from aios.knowledge_graph.core.manager import KnowledgeGraphManager
        from aios.knowledge_graph.core.models import EntityType
        
        # 创建管理器
        kg_manager = KnowledgeGraphManager(
            persist_path=":memory:",  # 使用内存数据库
            auto_save=False,
            enable_extraction=True
        )
        
        # 测试提取
        text = "Alice works at Google and uses Python."
        entities, relations = kg_manager.extract_from_text(text)
        
        print(f"✅ 知识图谱模块工作正常")
        print(f"   提取了 {len(entities)} 个实体，{len(relations)} 个关系")
        return True
        
    except Exception as e:
        print(f"❌ 知识图谱模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_integration():
    """测试集成"""
    print("\n测试集成...")
    
    try:
        from bundled_skills.browser import browser_skill
        from aios.knowledge_graph.core.manager import KnowledgeGraphManager
        
        # 创建知识图谱管理器
        kg_manager = KnowledgeGraphManager(
            persist_path=":memory:",
            auto_save=False,
            enable_extraction=True
        )
        
        # 测试浏览器 + 知识图谱
        print("\n  模拟网页知识提取流程...")
        
        # 模拟提取的文本
        text = """
        Example Domain is a website maintained by IANA.
        It is used for illustrative examples in documents.
        """
        
        # 提取知识
        entities, relations = kg_manager.extract_from_text(text)
        
        print(f"  ✅ 提取了 {len(entities)} 个实体")
        print(f"  ✅ 提取了 {len(relations)} 个关系")
        
        # 显示实体
        if entities:
            print(f"\n  实体示例:")
            for entity in entities[:3]:
                print(f"    - {entity.name} ({entity.type.value})")
        
        # 统计
        stats = kg_manager.get_stats()
        print(f"\n  图谱统计:")
        print(f"    实体数: {stats['entity_count']}")
        print(f"    关系数: {stats['relation_count']}")
        
        print("\n✅ 集成测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """主函数"""
    print("=" * 70)
    print("  综合示例集成测试")
    print("=" * 70)
    print()
    
    tests = [
        ("浏览器模块", test_browser_module),
        ("知识图谱模块", test_knowledge_graph_module),
        ("集成测试", test_integration),
    ]
    
    results = []
    for name, test_func in tests:
        result = await test_func()
        results.append(result)
    
    print()
    print("=" * 70)
    if all(results):
        passed = len(results)
        print(f"✅ 所有测试通过！({passed}/{passed})")
        print()
        print("综合示例已就绪，可以运行:")
        print("  python examples/integrated/web_knowledge_extractor.py")
        print("  python examples/integrated/news_knowledge_graph.py")
        print("  python examples/integrated/company_research.py")
    else:
        passed = sum(results)
        print(f"❌ 部分测试失败 ({passed}/{len(results)})")
        print()
        print("请检查:")
        print("  1. Playwright 是否已安装: pip install playwright")
        print("  2. 浏览器是否已下载: python -m playwright install")
        print("  3. spaCy 是否已安装: pip install spacy")
        print("  4. spaCy 模型是否已下载: python -m spacy download en_core_web_sm")
    print("=" * 70)
    
    return all(results)


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
