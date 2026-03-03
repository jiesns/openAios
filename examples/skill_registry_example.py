"""
技能注册表系统 - 示例

演示如何使用技能注册表系统管理技能。
"""

import logging
from pathlib import Path

from aios.skill_registry import (
    SkillManager,
    SkillMetadata,
    SkillRating,
    SkillSearchQuery,
    SkillCategory,
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def create_sample_skills(manager: SkillManager):
    """创建示例技能"""
    
    # 技能 1：天气预报
    weather_metadata = SkillMetadata(
        id="weather_forecast",
        name="天气预报",
        version="1.0.0",
        author="developer1",
        description="获取实时天气预报信息，支持全球主要城市",
        category=SkillCategory.UTILITY,
        tags=["weather", "forecast", "utility"],
        dependencies=["requests"],
        permissions=["network"],
        repository="https://github.com/example/weather-skill"
    )
    
    # 技能 2：待办事项
    todo_metadata = SkillMetadata(
        id="todo_manager",
        name="待办事项管理",
        version="1.2.0",
        author="developer2",
        description="管理个人待办事项，支持优先级和提醒",
        category=SkillCategory.PRODUCTIVITY,
        tags=["todo", "task", "productivity"],
        dependencies=[],
        permissions=["filesystem"]
    )
    
    # 技能 3：新闻摘要
    news_metadata = SkillMetadata(
        id="news_summary",
        name="新闻摘要",
        version="2.0.0",
        author="developer1",
        description="获取最新新闻并生成摘要",
        category=SkillCategory.DATA,
        tags=["news", "summary", "data"],
        dependencies=["requests", "beautifulsoup4"],
        permissions=["network"]
    )
    
    # 技能 4：代码格式化
    code_metadata = SkillMetadata(
        id="code_formatter",
        name="代码格式化",
        version="1.5.0",
        author="developer3",
        description="自动格式化多种编程语言的代码",
        category=SkillCategory.DEVELOPMENT,
        tags=["code", "format", "development"],
        dependencies=["black", "autopep8"],
        permissions=["filesystem"]
    )
    
    # 技能 5：音乐播放器
    music_metadata = SkillMetadata(
        id="music_player",
        name="音乐播放器",
        version="1.0.0",
        author="developer2",
        description="播放本地音乐文件",
        category=SkillCategory.ENTERTAINMENT,
        tags=["music", "player", "entertainment"],
        dependencies=["pygame"],
        permissions=["filesystem", "audio"]
    )
    
    # 注册技能
    skills = [
        weather_metadata,
        todo_metadata,
        news_metadata,
        code_metadata,
        music_metadata
    ]
    
    for metadata in skills:
        skill = manager.register_skill(metadata)
        logger.info(f"注册技能: {skill.metadata.name}")
    
    return skills


def demo_search(manager: SkillManager):
    """演示搜索功能"""
    logger.info("\n=== 搜索演示 ===")
    
    # 1. 关键词搜索
    logger.info("\n1. 搜索包含 'weather' 的技能:")
    query = SkillSearchQuery(keyword="weather")
    result = manager.search_skills(query)
    logger.info(f"找到 {result.total} 个技能")
    for skill in result.skills:
        logger.info(f"  - {skill.metadata.name}: {skill.metadata.description}")
    
    # 2. 分类搜索
    logger.info("\n2. 搜索 UTILITY 分类的技能:")
    query = SkillSearchQuery(category=SkillCategory.UTILITY)
    result = manager.search_skills(query)
    logger.info(f"找到 {result.total} 个技能")
    for skill in result.skills:
        logger.info(f"  - {skill.metadata.name}")
    
    # 3. 标签搜索
    logger.info("\n3. 搜索带有 'productivity' 标签的技能:")
    query = SkillSearchQuery(tags=["productivity"])
    result = manager.search_skills(query)
    logger.info(f"找到 {result.total} 个技能")
    for skill in result.skills:
        logger.info(f"  - {skill.metadata.name}")
    
    # 4. 作者搜索
    logger.info("\n4. 搜索 developer1 的技能:")
    query = SkillSearchQuery(author="developer1")
    result = manager.search_skills(query)
    logger.info(f"找到 {result.total} 个技能")
    for skill in result.skills:
        logger.info(f"  - {skill.metadata.name}")
    
    # 5. 组合搜索
    logger.info("\n5. 组合搜索（关键词 + 分类）:")
    query = SkillSearchQuery(
        keyword="code",
        category=SkillCategory.DEVELOPMENT
    )
    result = manager.search_skills(query)
    logger.info(f"找到 {result.total} 个技能")
    for skill in result.skills:
        logger.info(f"  - {skill.metadata.name}")


def demo_rating(manager: SkillManager):
    """演示评分功能"""
    logger.info("\n=== 评分演示 ===")
    
    # 添加评分
    ratings = [
        SkillRating("weather_forecast", "user1", 5, "非常好用！"),
        SkillRating("weather_forecast", "user2", 4, "不错"),
        SkillRating("weather_forecast", "user3", 5, "很准确"),
        SkillRating("todo_manager", "user1", 4, "功能齐全"),
        SkillRating("todo_manager", "user2", 5, "界面友好"),
        SkillRating("news_summary", "user1", 3, "还可以"),
        SkillRating("code_formatter", "user1", 5, "必备工具"),
        SkillRating("music_player", "user1", 4, "音质不错"),
    ]
    
    for rating in ratings:
        manager.add_rating(rating)
    
    # 查看评分
    logger.info("\n技能评分:")
    skills = manager.list_skills()
    for skill in skills:
        ratings = manager.get_skill_ratings(skill.metadata.id)
        logger.info(
            f"{skill.metadata.name}: {skill.metadata.rating}星 "
            f"({len(ratings)} 个评分)"
        )


def demo_install(manager: SkillManager):
    """演示安装功能"""
    logger.info("\n=== 安装演示 ===")
    
    # 注意：这里只是演示，实际安装需要真实的技能文件
    logger.info("\n模拟安装技能（实际需要技能文件）:")
    
    skills_to_install = ["weather_forecast", "todo_manager", "code_formatter"]
    
    for skill_id in skills_to_install:
        skill = manager.get_skill(skill_id)
        if skill:
            logger.info(f"技能 {skill.metadata.name}:")
            logger.info(f"  - 依赖: {skill.metadata.dependencies}")
            logger.info(f"  - 权限: {skill.metadata.permissions}")
            # logger.info(f"  - 安装状态: {'已安装' if skill.installed else '未安装'}")


def demo_list(manager: SkillManager):
    """演示列表功能"""
    logger.info("\n=== 列表演示 ===")
    
    # 列出所有技能
    logger.info("\n所有技能:")
    skills = manager.list_skills()
    for skill in skills:
        logger.info(
            f"  - {skill.metadata.name} (v{skill.metadata.version}) "
            f"by {skill.metadata.author}"
        )
    
    # 按分类列出
    logger.info("\n按分类列出:")
    for category in SkillCategory:
        skills = manager.list_skills(category=category)
        if skills:
            logger.info(f"{category.value}:")
            for skill in skills:
                logger.info(f"  - {skill.metadata.name}")


def demo_stats(manager: SkillManager):
    """演示统计功能"""
    logger.info("\n=== 统计信息 ===")
    
    stats = manager.get_stats()
    
    logger.info(f"\n总技能数: {stats['total_skills']}")
    logger.info(f"已安装: {stats['installed_skills']}")
    logger.info(f"总评分数: {stats['total_ratings']}")
    logger.info(f"平均评分: {stats['avg_rating']:.1f}星")
    logger.info(f"安装率: {stats['install_rate']:.1%}")
    
    logger.info("\n分类统计:")
    for category, count in stats['categories'].items():
        if count > 0:
            logger.info(f"  {category}: {count} 个技能")


def main():
    """主函数"""
    
    # 创建工作目录
    workspace = Path("./workspace/skill_registry")
    workspace.mkdir(parents=True, exist_ok=True)
    
    # 创建管理器
    manager = SkillManager(
        registry_path=workspace / "registry",
        install_dir=workspace / "skills"
    )
    
    logger.info("=== 技能注册表系统演示 ===")
    
    # 创建示例技能
    logger.info("\n创建示例技能...")
    create_sample_skills(manager)
    
    # 演示搜索
    demo_search(manager)
    
    # 演示评分
    demo_rating(manager)
    
    # 演示安装
    demo_install(manager)
    
    # 演示列表
    demo_list(manager)
    
    # 演示统计
    demo_stats(manager)
    
    logger.info("\n=== 演示完成 ===")


if __name__ == "__main__":
    main()
