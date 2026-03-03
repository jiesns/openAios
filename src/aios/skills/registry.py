"""
AIOS v2 技能注册表

提供技能搜索、注册和管理功能。
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from .models import Skill, SkillMetadata


logger = logging.getLogger(__name__)


class SkillRegistry:
    """
    技能注册表
    
    管理技能的注册、搜索和元数据。
    """
    
    def __init__(self, registry_path: Path):
        """
        初始化技能注册表
        
        Args:
            registry_path: 注册表存储路径
        """
        self.registry_path = Path(registry_path)
        self.registry_file = self.registry_path / "registry.json"
        self.skills: Dict[str, SkillMetadata] = {}
        
        # 确保目录存在
        self.registry_path.mkdir(parents=True, exist_ok=True)
        
        # 加载注册表
        self._load_registry()
        
        logger.info(f"技能注册表已初始化: {len(self.skills)} 个技能")
    
    def _load_registry(self) -> None:
        """从文件加载注册表"""
        if not self.registry_file.exists():
            logger.info("注册表文件不存在，创建新的注册表")
            self._save_registry()
            return
        
        try:
            with open(self.registry_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            self.skills = {}
            for skill_data in data:
                metadata = SkillMetadata.from_dict(skill_data)
                self.skills[metadata.id] = metadata
            
            logger.info(f"加载 {len(self.skills)} 个技能")
            
        except Exception as e:
            logger.error(f"加载注册表失败: {e}", exc_info=True)
            self.skills = {}
    
    def _save_registry(self) -> None:
        """保存注册表到文件"""
        try:
            data = [skill.to_dict() for skill in self.skills.values()]
            
            with open(self.registry_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"注册表已保存: {len(self.skills)} 个技能")
            
        except Exception as e:
            logger.error(f"保存注册表失败: {e}", exc_info=True)
    
    async def register_skill(self, metadata: SkillMetadata) -> bool:
        """
        注册技能
        
        Args:
            metadata: 技能元数据
            
        Returns:
            是否注册成功
        """
        try:
            # 检查是否已存在
            if metadata.id in self.skills:
                logger.warning(f"技能已存在，将被更新: {metadata.id}")
            
            # 更新时间
            metadata.updated_at = datetime.now()
            
            # 保存到内存
            self.skills[metadata.id] = metadata
            
            # 保存到文件
            self._save_registry()
            
            logger.info(f"技能注册成功: {metadata.name} ({metadata.id})")
            return True
            
        except Exception as e:
            logger.error(f"注册技能失败: {e}", exc_info=True)
            return False
    
    async def unregister_skill(self, skill_id: str) -> bool:
        """
        注销技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否注销成功
        """
        try:
            if skill_id not in self.skills:
                logger.warning(f"技能不存在: {skill_id}")
                return False
            
            del self.skills[skill_id]
            self._save_registry()
            
            logger.info(f"技能注销成功: {skill_id}")
            return True
            
        except Exception as e:
            logger.error(f"注销技能失败: {e}", exc_info=True)
            return False
    
    async def search(
        self,
        query: str,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 50
    ) -> List[SkillMetadata]:
        """
        搜索技能
        
        Args:
            query: 搜索关键词
            category: 类别过滤
            tags: 标签过滤
            limit: 结果数量限制
            
        Returns:
            匹配的技能列表
        """
        try:
            if not query or not query.strip():
                logger.warning("搜索查询为空")
                return []
            
            query_lower = query.lower()
            results = []
            
            for skill in self.skills.values():
                # 类别过滤
                if category and skill.category != category:
                    continue
                
                # 标签过滤
                if tags and not any(tag in skill.tags for tag in tags):
                    continue
                
                # 关键词匹配
                if (query_lower in skill.name.lower() or
                    query_lower in skill.description.lower() or
                    any(query_lower in tag.lower() for tag in skill.tags)):
                    results.append(skill)
            
            # 按评分排序
            results.sort(key=lambda s: s.rating, reverse=True)
            
            # 限制结果数量
            results = results[:limit]
            
            logger.info(f"搜索 '{query}' 找到 {len(results)} 个结果")
            return results
            
        except Exception as e:
            logger.error(f"搜索失败: {e}", exc_info=True)
            return []
    
    async def get_skill(self, skill_id: str) -> Optional[SkillMetadata]:
        """
        获取技能元数据
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            技能元数据，如果不存在则返回 None
        """
        return self.skills.get(skill_id)
    
    async def list_skills(
        self,
        category: Optional[str] = None,
        sort_by: str = "rating"
    ) -> List[SkillMetadata]:
        """
        列出所有技能
        
        Args:
            category: 类别过滤
            sort_by: 排序字段（rating, downloads, name）
            
        Returns:
            技能列表
        """
        try:
            skills = list(self.skills.values())
            
            # 类别过滤
            if category:
                skills = [s for s in skills if s.category == category]
            
            # 排序
            if sort_by == "rating":
                skills.sort(key=lambda s: s.rating, reverse=True)
            elif sort_by == "downloads":
                skills.sort(key=lambda s: s.downloads, reverse=True)
            elif sort_by == "name":
                skills.sort(key=lambda s: s.name)
            
            return skills
            
        except Exception as e:
            logger.error(f"列出技能失败: {e}", exc_info=True)
            return []
    
    async def rate_skill(self, skill_id: str, rating: float) -> bool:
        """
        评分技能
        
        Args:
            skill_id: 技能 ID
            rating: 评分（0-5）
            
        Returns:
            是否评分成功
        """
        try:
            skill = self.skills.get(skill_id)
            if not skill:
                logger.error(f"技能不存在: {skill_id}")
                return False
            
            # 验证评分范围
            if not 0 <= rating <= 5:
                logger.error(f"评分超出范围: {rating}")
                return False
            
            # 简化处理：直接更新评分
            # 实际应该计算平均值
            skill.rating = rating
            skill.updated_at = datetime.now()
            
            self._save_registry()
            
            logger.info(f"技能评分成功: {skill_id} - {rating}")
            return True
            
        except Exception as e:
            logger.error(f"评分失败: {e}", exc_info=True)
            return False
    
    async def increment_downloads(self, skill_id: str) -> bool:
        """
        增加下载计数
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        try:
            skill = self.skills.get(skill_id)
            if not skill:
                logger.error(f"技能不存在: {skill_id}")
                return False
            
            skill.downloads += 1
            skill.updated_at = datetime.now()
            
            self._save_registry()
            
            logger.debug(f"下载计数已更新: {skill_id} - {skill.downloads}")
            return True
            
        except Exception as e:
            logger.error(f"更新下载计数失败: {e}", exc_info=True)
            return False
    
    def get_stats(self) -> Dict[str, any]:
        """
        获取统计信息
        
        Returns:
            统计数据
        """
        total_skills = len(self.skills)
        total_downloads = sum(s.downloads for s in self.skills.values())
        avg_rating = (
            sum(s.rating for s in self.skills.values()) / total_skills
            if total_skills > 0 else 0
        )
        
        categories = {}
        for skill in self.skills.values():
            categories[skill.category] = categories.get(skill.category, 0) + 1
        
        return {
            "total_skills": total_skills,
            "total_downloads": total_downloads,
            "average_rating": round(avg_rating, 2),
            "categories": categories
        }
    
    def __repr__(self) -> str:
        return f"SkillRegistry(skills={len(self.skills)}, path={self.registry_path})"
