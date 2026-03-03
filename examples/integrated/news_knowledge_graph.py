"""新闻知识图谱构建器

这个示例展示如何从新闻网站构建知识图谱：
1. 抓取新闻列表
2. 提取每篇新闻的内容
3. 构建新闻知识图谱
4. 分析新闻中的实体关系
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bundled_skills.browser import browser_skill
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType


async def extract_news_links(url: str, link_selector: str = "a"):
    """提取新闻链接
    
    Args:
        url: 新闻列表页 URL
        link_selector: 链接选择器
        
    Returns:
        新闻链接列表
    """
    print(f"\n提取新闻链接: {url}")
    
    # 导航到新闻列表页
    result = await browser_skill.navigate(url)
    if result["status"] != "success":
        print(f"❌ 导航失败")
        return []
    
    # 使用 JavaScript 提取所有链接
    result = await browser_skill.evaluate(f"""
        () => {{
            const links = Array.from(document.querySelectorAll('{link_selector}'));
            return links
                .map(a => ({{
                    href: a.href,
                    text: a.textContent.trim()
                }}))
                .filter(link => link.href && link.text)
                .slice(0, 5);  // 限制为前 5 个链接
        }}
    """)
    
    if result["status"] == "success":
        links = result["data"]["result"]
        print(f"✅ 找到 {len(links)} 个链接")
        return links
    
    return []


async def process_news_article(url: str, title: str, kg_manager: KnowledgeGraphManager):
    """处理单篇新闻
    
    Args:
        url: 新闻 URL
        title: 新闻标题
        kg_manager: 知识图谱管理器
    """
    print(f"\n处理新闻: {title}")
    
    # 导航到新闻页面
    result = await browser_skill.navigate(url)
    if result["status"] != "success":
        print(f"❌ 无法访问")
        return
    
    # 提取新闻内容
    selectors = ["article", ".article-content", ".content", "main"]
    content = None
    
    for selector in selectors:
        try:
            result = await browser_skill.get_text(selector)
            if result["status"] == "success":
                content = result["data"]["text"]
                break
        except Exception:
            continue
    
    if not content:
        print(f"❌ 无法提取内容")
        return
    
    # 限制内容长度
    if len(content) > 3000:
        content = content[:3000]
    
    # 提取知识
    entities, relations = kg_manager.extract_from_text(content)
    
    # 创建新闻实体
    news_entity = Entity(
        id=Entity.generate_id(),
        type=EntityType.EVENT,
        name=title,
        attributes={
            "url": url,
            "date": datetime.now().isoformat(),
            "content_preview": content[:200]
        },
        confidence=1.0
    )
    kg_manager.add_entity(news_entity)
    
    # 将提取的实体与新闻关联
    for entity in entities[:10]:  # 限制关联数量
        relation = Relation(
            id=Relation.generate_id(),
            source_id=news_entity.id,
            target_id=entity.id,
            type=RelationType.CONTAINS,
            confidence=0.8,
            is_inferred=False
        )
        kg_manager.add_relation(relation)
    
    print(f"✅ 提取了 {len(entities)} 个实体，{len(relations)} 个关系")


async def main():
    """主函数"""
    print("=" * 70)
    print("  新闻知识图谱构建器")
    print("=" * 70)
    
    # 创建知识图谱管理器
    print("\n初始化知识图谱管理器...")
    kg_manager = KnowledgeGraphManager(
        persist_path="data/news_knowledge.db",
        auto_save=True,
        enable_extraction=True
    )
    
    try:
        # 示例：使用 Example.com（实际使用时替换为真实新闻网站）
        print("\n注意: 这是一个演示示例")
        print("实际使用时，请替换为真实的新闻网站 URL")
        
        # 模拟新闻处理
        demo_url = "https://example.com"
        demo_title = "Example Domain - 示例网站"
        
        await process_news_article(demo_url, demo_title, kg_manager)
        
        # 分析结果
        print("\n" + "=" * 70)
        print("  知识图谱分析")
        print("=" * 70)
        
        stats = kg_manager.get_stats()
        print(f"\n📊 统计信息:")
        print(f"   实体数: {stats['entity_count']}")
        print(f"   关系数: {stats['relation_count']}")
        
        # 查询新闻事件
        events = kg_manager.get_entities_by_type(EntityType.EVENT)
        print(f"\n📰 新闻事件 ({len(events)} 个):")
        for event in events:
            print(f"   - {event.name}")
            if event.attributes:
                print(f"     URL: {event.attributes.get('url', 'N/A')}")
        
        # 查询人物
        persons = kg_manager.get_entities_by_type(EntityType.PERSON)
        if persons:
            print(f"\n👥 提到的人物 ({len(persons)} 个):")
            for person in persons[:10]:
                print(f"   - {person.name}")
        
        # 查询组织
        orgs = kg_manager.get_entities_by_type(EntityType.ORGANIZATION)
        if orgs:
            print(f"\n🏢 提到的组织 ({len(orgs)} 个):")
            for org in orgs[:10]:
                print(f"   - {org.name}")
        
        # 导出知识图谱
        print(f"\n💾 导出知识图谱...")
        kg_manager.export_to_file("data/news_knowledge_export.json")
        print(f"✅ 已导出到: data/news_knowledge_export.json")
        
        print("\n" + "=" * 70)
        print("  完成！")
        print("=" * 70)
        
        print("\n💡 使用建议:")
        print("  1. 修改代码中的 URL 为真实新闻网站")
        print("  2. 调整选择器以匹配目标网站结构")
        print("  3. 使用知识图谱 API 进行高级查询")
        print("  4. 实现推理功能发现隐藏关系")
        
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
