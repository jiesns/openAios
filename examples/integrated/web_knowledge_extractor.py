"""网页知识提取系统

这个示例展示如何结合浏览器自动化和知识图谱：
1. 使用浏览器自动化抓取网页内容
2. 从网页内容中提取实体和关系
3. 构建知识图谱
4. 查询和分析知识图谱
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bundled_skills.browser import browser_skill
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import EntityType


async def extract_knowledge_from_url(url: str, kg_manager: KnowledgeGraphManager):
    """从 URL 提取知识
    
    Args:
        url: 目标 URL
        kg_manager: 知识图谱管理器
    """
    print(f"\n{'='*70}")
    print(f"  正在处理: {url}")
    print(f"{'='*70}")
    
    # 1. 导航到网页
    print("\n[1/4] 导航到网页...")
    result = await browser_skill.navigate(url)
    
    if result["status"] != "success":
        print(f"❌ 导航失败: {result.get('error')}")
        return
    
    print(f"✅ 页面标题: {result['data']['title']}")
    
    # 2. 提取页面文本
    print("\n[2/4] 提取页面内容...")
    
    # 获取主要内容（尝试多个选择器）
    selectors = ["article", "main", ".content", "#content", "body"]
    text_content = None
    
    for selector in selectors:
        try:
            result = await browser_skill.get_text(selector)
            if result["status"] == "success":
                text_content = result["data"]["text"]
                print(f"✅ 从 '{selector}' 提取了 {len(text_content)} 个字符")
                break
        except Exception:
            continue
    
    if not text_content:
        print("❌ 无法提取页面内容")
        return
    
    # 限制文本长度（避免处理过长文本）
    if len(text_content) > 5000:
        text_content = text_content[:5000]
        print(f"⚠️  文本过长，截取前 5000 个字符")
    
    # 3. 从文本提取知识
    print("\n[3/4] 从文本提取知识...")
    entities, relations = kg_manager.extract_from_text(text_content)
    
    print(f"✅ 提取到 {len(entities)} 个实体")
    print(f"✅ 提取到 {len(relations)} 个关系")
    
    # 显示提取的实体
    if entities:
        print("\n实体示例:")
        for entity in entities[:5]:
            print(f"  - {entity.name} ({entity.type.value})")
        if len(entities) > 5:
            print(f"  ... 还有 {len(entities) - 5} 个实体")
    
    # 显示提取的关系
    if relations:
        print("\n关系示例:")
        for relation in relations[:3]:
            source = kg_manager.get_entity(relation.source_id)
            target = kg_manager.get_entity(relation.target_id)
            if source and target:
                print(f"  - {source.name} {relation.type.value} {target.name}")
        if len(relations) > 3:
            print(f"  ... 还有 {len(relations) - 3} 个关系")
    
    # 4. 分析知识图谱
    print("\n[4/4] 分析知识图谱...")
    stats = kg_manager.get_stats()
    print(f"✅ 图谱统计:")
    print(f"   总实体数: {stats['entity_count']}")
    print(f"   总关系数: {stats['relation_count']}")
    print(f"   实体类型: {stats.get('entity_types', {})}")


async def main():
    """主函数"""
    print("=" * 70)
    print("  网页知识提取系统")
    print("=" * 70)
    print("\n这个示例展示如何结合浏览器自动化和知识图谱：")
    print("1. 自动抓取网页内容")
    print("2. 提取实体和关系")
    print("3. 构建知识图谱")
    print("4. 分析和查询")
    
    # 创建知识图谱管理器
    print("\n初始化知识图谱管理器...")
    kg_manager = KnowledgeGraphManager(
        persist_path="data/web_knowledge.db",
        auto_save=True,
        enable_extraction=True
    )
    print("✅ 知识图谱管理器已初始化")
    
    # 要抓取的 URL 列表
    urls = [
        "https://example.com",
        # 可以添加更多 URL
    ]
    
    try:
        # 处理每个 URL
        for url in urls:
            await extract_knowledge_from_url(url, kg_manager)
        
        # 最终统计
        print("\n" + "=" * 70)
        print("  最终统计")
        print("=" * 70)
        
        stats = kg_manager.get_stats()
        print(f"\n📊 知识图谱统计:")
        print(f"   总实体数: {stats['entity_count']}")
        print(f"   总关系数: {stats['relation_count']}")
        
        # 按类型统计实体
        print(f"\n📋 实体类型分布:")
        for entity_type, count in stats.get('entity_types', {}).items():
            print(f"   {entity_type}: {count}")
        
        # 查询示例
        print(f"\n🔍 查询示例:")
        
        # 查询所有人物
        persons = kg_manager.get_entities_by_type(EntityType.PERSON)
        if persons:
            print(f"\n人物 ({len(persons)} 个):")
            for person in persons[:5]:
                print(f"   - {person.name}")
        
        # 查询所有组织
        orgs = kg_manager.get_entities_by_type(EntityType.ORGANIZATION)
        if orgs:
            print(f"\n组织 ({len(orgs)} 个):")
            for org in orgs[:5]:
                print(f"   - {org.name}")
        
        # 保存图谱
        print(f"\n💾 保存知识图谱...")
        kg_manager.export_to_file("data/web_knowledge_export.json")
        print(f"✅ 已导出到: data/web_knowledge_export.json")
        
        print("\n" + "=" * 70)
        print("  完成！")
        print("=" * 70)
        print("\n下一步:")
        print("  1. 查看导出的知识图谱: data/web_knowledge_export.json")
        print("  2. 使用知识图谱 API 查询数据")
        print("  3. 可视化知识图谱")
        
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
