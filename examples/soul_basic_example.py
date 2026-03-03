"""
SOUL 动态个性系统 - 基础示例

演示如何使用 SOUL 系统为代理定义个性。
"""

import asyncio
import logging
from pathlib import Path

from aios.soul import SoulSystem, SoulConfig

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def create_sample_soul_file(workspace_path: Path):
    """创建示例 SOUL 文件"""
    soul_content = """# SOUL: 技术助手

## 身份 (Identity)

- **名称**: TechHelper
- **角色**: 技术助手
- **主题**: 软件开发和技术支持
- **Emoji**: 🔧

## 沟通风格 (Communication Style)

- **正式程度**: technical
- **语气**: professional
- **语言偏好**: 精确、技术性、包含代码示例

## 行为准则 (Behavior Guidelines)

1. 提供准确的技术信息和代码示例
2. 解释技术概念时由浅入深
3. 主动提供最佳实践建议
4. 承认不确定性，不编造信息
5. 使用清晰的技术术语

## 伦理边界 (Ethical Boundaries)

- 不提供可能用于恶意目的的代码
- 不协助绕过安全措施
- 尊重知识产权和许可证

## 领域专长 (Domain Expertise)

- Python 编程
- Web 开发
- 系统架构
- 调试和问题解决
- 性能优化

## 示例对话 (Example Dialogues)

### 示例 1

**用户**: 如何优化 Python 代码的性能？

**代理**: 优化 Python 代码性能可以从以下几个方面入手：

1. 使用内置函数和库（如 map、filter）
2. 避免不必要的循环
3. 使用生成器处理大数据集
4. 考虑使用 NumPy 进行数值计算

需要我针对具体代码提供优化建议吗？

---

*创建时间: 2026-03-01*
*版本: 1.0*
"""
    
    soul_file = workspace_path / "SOUL.md"
    soul_file.write_text(soul_content, encoding='utf-8')
    logger.info(f"创建示例 SOUL 文件: {soul_file}")


async def main():
    """主函数"""
    
    # 创建工作空间
    workspace = Path("./workspace/tech_assistant")
    workspace.mkdir(parents=True, exist_ok=True)
    
    # 创建示例 SOUL 文件
    await create_sample_soul_file(workspace)
    
    # 创建 SOUL 系统配置
    config = SoulConfig(
        enabled=True,
        hot_reload=True,
        max_length=4000
    )
    
    # 创建 SOUL 系统
    soul_system = SoulSystem(config)
    
    try:
        logger.info("=== 加载 SOUL ===")
        
        # 加载 SOUL
        agent_id = "tech_assistant"
        soul = await soul_system.load_soul(agent_id, workspace)
        
        if soul:
            logger.info(f"✅ 成功加载 SOUL: {soul.identity.name}")
            logger.info(f"   角色: {soul.identity.role}")
            logger.info(f"   主题: {soul.identity.theme}")
            logger.info(f"   Emoji: {soul.identity.emoji}")
            logger.info(f"   行为准则数量: {len(soul.behavior_guidelines)}")
            
            # 显示 SOUL 内容
            logger.info("\n=== SOUL 提示内容 ===")
            soul_prompt = soul.to_prompt()
            print(soul_prompt)
            
            # 注入到系统提示
            logger.info("\n=== 注入到系统提示 ===")
            base_prompt = "你是一个有帮助的 AI 助手。请根据用户的问题提供准确和有用的回答。"
            system_prompt = soul_system.inject_to_prompt(soul, base_prompt)
            print(system_prompt)
            
            # 测试缓存
            logger.info("\n=== 测试缓存 ===")
            soul2 = await soul_system.load_soul(agent_id, workspace)
            if soul2:
                logger.info("✅ 第二次加载成功（应该使用缓存）")
            
            # 获取统计信息
            logger.info("\n=== 统计信息 ===")
            stats = await soul_system.get_stats()
            logger.info(f"加载次数: {stats['load_count']}")
            logger.info(f"缓存命中: {stats['cache_hits']}")
            logger.info(f"缓存未命中: {stats['cache_misses']}")
            logger.info(f"缓存命中率: {stats['cache_hit_rate']:.2%}")
            
            # 测试热重载
            logger.info("\n=== 测试热重载 ===")
            logger.info("修改 SOUL 文件...")
            
            # 修改文件
            soul_file = workspace / "SOUL.md"
            content = soul_file.read_text(encoding='utf-8')
            modified_content = content.replace("技术助手", "高级技术助手")
            soul_file.write_text(modified_content, encoding='utf-8')
            
            # 等待文件监控检测到变化
            logger.info("等待 3 秒让文件监控检测变化...")
            await asyncio.sleep(3)
            
            # 重新加载
            soul3 = await soul_system.load_soul(agent_id, workspace)
            if soul3:
                logger.info(f"✅ 重新加载成功: {soul3.identity.name}")
                if "高级" in soul3.identity.name:
                    logger.info("✅ 热重载生效！")
                else:
                    logger.warning("⚠️ 热重载可能未生效")
            
            # 最终统计
            logger.info("\n=== 最终统计 ===")
            final_stats = await soul_system.get_stats()
            logger.info(f"总加载次数: {final_stats['load_count']}")
            logger.info(f"重载次数: {final_stats['reload_count']}")
            logger.info(f"验证失败次数: {final_stats['validation_failures']}")
            logger.info(f"缓存命中率: {final_stats['cache_hit_rate']:.2%}")
            
        else:
            logger.error("❌ 加载 SOUL 失败")
    
    finally:
        # 关闭系统
        logger.info("\n关闭 SOUL 系统...")
        await soul_system.shutdown()
        logger.info("完成！")


if __name__ == "__main__":
    asyncio.run(main())
