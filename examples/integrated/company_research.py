"""公司研究助手

这个示例展示如何使用浏览器自动化和知识图谱进行公司研究：
1. 抓取公司网站信息
2. 提取公司相关实体（人物、产品、技术）
3. 构建公司知识图谱
4. 分析公司关系网络
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bundled_skills.browser import browser_skill
from aios.knowledge_graph.core.manager import KnowledgeGraphManager
from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.inference.inference_engine import InferenceEngine


async def research_company(company_name: str, website_url: str, kg_manager: KnowledgeGraphManager):
    """研究公司
    
    Args:
        company_name: 公司名称
        website_url: 公司网站 URL
        kg_manager: 知识图谱管理器
    """
    print(f"\n{'='*70}")
    print(f"  研究公司: {company_name}")
    print(f"{'='*70}")
    
    # 1. 创建公司实体
    print("\n[1/5] 创建公司实体...")
    company_entity = Entity(
        id=Entity.generate_id(),
        type=EntityType.ORGANIZATION,
        name=company_name,
        attributes={"website": website_url},
        confidence=1.0
    )
    kg_manager.add_entity(company_entity)
    print(f"✅ 已创建公司实体: {company_name}")
    
    # 2. 抓取公司网站
    print(f"\n[2/5] 访问公司网站...")
    result = await browser_skill.navigate(website_url)
    
    if result["status"] != "success":
        print(f"❌ 无法访问网站")
        return
    
    print(f"✅ 网站标题: {result['data']['title']}")
    
    # 3. 提取关于页面
    print(f"\n[3/5] 提取公司信息...")
    
    # 尝试查找"关于"页面链接
    about_links = await browser_skill.evaluate("""
        () => {
            const links = Array.from(document.querySelectorAll('a'));
            return links
                .filter(a => /about|关于|公司简介/i.test(a.textContent))
                .map(a => a.href)
                .slice(0, 1);
        }
    """)
    
    # 提取主页内容
    result = await browser_skill.get_text("body")
    if result["status"] == "success":
        content = result["data"]["text"]
        
        # 限制内容长度
        if len(content) > 5000:
            content = content[:5000]
        
        # 提取知识
        entities, relations = kg_manager.extract_from_text(content)
        
        print(f"✅ 从主页提取了 {len(entities)} 个实体")
        
        # 将实体与公司关联
        for entity in entities:
            # 创建关系
            if entity.type == EntityType.PERSON:
                relation_type = RelationType.WORKS_ON
            elif entity.type == EntityType.TECHNOLOGY:
                relation_type = RelationType.USES
            else:
                relation_type = RelationType.RELATED_TO
            
            relation = Relation(
                id=Relation.generate_id(),
                source_id=entity.id,
                target_id=company_entity.id,
                type=relation_type,
                confidence=0.7,
                is_inferred=False
            )
            kg_manager.add_relation(relation)
    
    # 4. 截图保存
    print(f"\n[4/5] 保存网站截图...")
    screenshot_path = f"data/screenshots/{company_name.replace(' ', '_')}.png"
    await browser_skill.screenshot(screenshot_path, full_page=True)
    print(f"✅ 截图已保存: {screenshot_path}")
    
    # 5. 分析公司关系
    print(f"\n[5/5] 分析公司关系...")
    
    # 获取公司的邻居节点
    neighbors = kg_manager.get_neighbors(company_entity.id)
    
    print(f"\n📊 公司关系分析:")
    print(f"   关联实体数: {len(neighbors)}")
    
    # 按类型分组
    by_type = {}
    for neighbor in neighbors:
        entity_type = neighbor.type.value
        if entity_type not in by_type:
            by_type[entity_type] = []
        by_type[entity_type].append(neighbor.name)
    
    for entity_type, names in by_type.items():
        print(f"\n   {entity_type} ({len(names)} 个):")
        for name in names[:5]:
            print(f"     - {name}")
        if len(names) > 5:
            print(f"     ... 还有 {len(names) - 5} 个")


async def main():
    """主函数"""
    print("=" * 70)
    print("  公司研究助手")
    print("=" * 70)
    print("\n这个示例展示如何使用浏览器自动化和知识图谱进行公司研究")
    
    # 创建知识图谱管理器
    print("\n初始化知识图谱管理器...")
    kg_manager = KnowledgeGraphManager(
        persist_path="data/company_research.db",
        auto_save=True,
        enable_extraction=True
    )
    
    try:
        # 研究的公司列表
        companies = [
            ("Example Company", "https://example.com"),
            # 可以添加更多公司
        ]
        
        # 研究每个公司
        for company_name, website_url in companies:
            await research_company(company_name, website_url, kg_manager)
        
        # 使用推理引擎发现隐藏关系
        print("\n" + "=" * 70)
        print("  推理分析")
        print("=" * 70)
        
        print("\n运行推理引擎...")
        inference_engine = InferenceEngine(kg_manager.graph_store)
        inferred = inference_engine.infer_all()
        
        print(f"✅ 推理出 {len(inferred)} 个新关系")
        
        if inferred:
            print("\n推理关系示例:")
            for rel in inferred[:5]:
                source = kg_manager.get_entity(rel.source_id)
                target = kg_manager.get_entity(rel.target_id)
                if source and target:
                    print(f"  - {source.name} {rel.type.value} {target.name}")
                    print(f"    (置信度: {rel.confidence:.2f})")
        
        # 最终统计
        print("\n" + "=" * 70)
        print("  最终报告")
        print("=" * 70)
        
        stats = kg_manager.get_stats()
        print(f"\n📊 知识图谱统计:")
        print(f"   总实体数: {stats['entity_count']}")
        print(f"   总关系数: {stats['relation_count']}")
        
        # 按类型统计
        print(f"\n📋 实体类型分布:")
        for entity_type, count in stats.get('entity_types', {}).items():
            print(f"   {entity_type}: {count}")
        
        # 查询公司
        companies = kg_manager.get_entities_by_type(EntityType.ORGANIZATION)
        print(f"\n🏢 研究的公司 ({len(companies)} 个):")
        for company in companies:
            print(f"   - {company.name}")
            neighbors = kg_manager.get_neighbors(company.id)
            print(f"     关联实体: {len(neighbors)} 个")
        
        # 导出知识图谱
        print(f"\n💾 导出知识图谱...")
        kg_manager.export_to_file("data/company_research_export.json")
        print(f"✅ 已导出到: data/company_research_export.json")
        
        print("\n" + "=" * 70)
        print("  完成！")
        print("=" * 70)
        
        print("\n💡 下一步:")
        print("  1. 查看导出的知识图谱")
        print("  2. 使用可视化工具展示公司关系网络")
        print("  3. 进行更深入的推理分析")
        print("  4. 比较不同公司的技术栈和团队")
        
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
