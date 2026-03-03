"""
技能注册表 - 负责技能的存储、搜索和管理
"""

import json
import logging
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from .models import (
    Skill,
    SkillMetadata,
    SkillRating,
    SkillSearchQuery,
    SkillSearchResult,
    SkillCategory,
    SkillStatus,
)

logger = logging.getLogger(__name__)


class SkillRegistry:
    """技能注册表"""
    
    def __init__(self, registry_path: Path):
        """
        初始化注册表
        
        Args:
            registry_path: 注册表数据目录
        """
        self.registry_path = registry_path
        self.skills_file = registry_path / "skills.json"
        self.ratings_file = registry_path / "ratings.json"
        
        # 确保目录存在
        self.registry_path.mkdir(parents=True, exist_ok=True)
        
        # 加载数据
        self._skills: Dict[str, Skill] = {}
        self._ratings: List[SkillRating] = []
        self._load_data()
    
    def _load_data(self):
        """加载注册表数据"""
        try:
            # 加载技能
            if self.skills_file.exists():
                with open(self.skills_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for skill_data in data.get('skills', []):
                        skill = Skill.from_dict(skill_data)
                        self._skills[skill.metadata.id] = skill
                logger.info(f"加载了 {len(self._skills)} 个技能")
            
            # 加载评分
            if self.ratings_file.exists():
                with open(self.ratings_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for rating_data in data.get('ratings', []):
                        rating = SkillRating.from_dict(rating_data)
                        self._ratings.append(rating)
                logger.info(f"加载了 {len(self._ratings)} 个评分")
                
        except Exception as e:
            logger.error(f"加载注册表数据失败: {e}")
    
    def _save_skills(self):
        """保存技能数据"""
        try:
            data = {
                'skills': [skill.to_dict() for skill in self._skills.values()],
                'updated_at': datetime.now().isoformat()
            }
            with open(self.skills_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug("技能数据已保存")
        except Exception as e:
            logger.error(f"保存技能数据失败: {e}")
    
    def _save_ratings(self):
        """保存评分数据"""
        try:
            data = {
                'ratings': [rating.to_dict() for rating in self._ratings],
                'updated_at': datetime.now().isoformat()
            }
            with open(self.ratings_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug("评分数据已保存")
        except Exception as e:
            logger.error(f"保存评分数据失败: {e}")
    
    def register_skill(self, metadata: SkillMetadata, file_path: Optional[str] = None) -> Skill:
        """
        注册技能
        
        Args:
            metadata: 技能元数据
            file_path: 技能文件路径
            
        Returns:
            注册的技能
        """
        # 设置时间戳
        if not metadata.created_at:
            metadata.created_at = datetime.now()
        metadata.updated_at = datetime.now()
        
        # 创建技能
        skill = Skill(
            metadata=metadata,
            file_path=file_path,
            installed=False
        )
        
        # 保存到注册表
        self._skills[metadata.id] = skill
        self._save_skills()
        
        logger.info(f"注册技能: {metadata.name} ({metadata.id})")
        return skill
    
    def unregister_skill(self, skill_id: str) -> bool:
        """
        注销技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        if skill_id in self._skills:
            del self._skills[skill_id]
            self._save_skills()
            logger.info(f"注销技能: {skill_id}")
            return True
        return False
    
    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """
        获取技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            技能对象或 None
        """
        return self._skills.get(skill_id)
    
    def search_skills(self, query: SkillSearchQuery) -> SkillSearchResult:
        """
        搜索技能
        
        Args:
            query: 搜索查询
            
        Returns:
            搜索结果
        """
        # 过滤技能
        filtered_skills = []
        
        for skill in self._skills.values():
            # 关键词搜索
            if query.keyword:
                keyword_lower = query.keyword.lower()
                if not (
                    keyword_lower in skill.metadata.name.lower() or
                    keyword_lower in skill.metadata.description.lower() or
                    any(keyword_lower in tag.lower() for tag in skill.metadata.tags)
                ):
                    continue
            
            # 分类过滤
            if query.category and skill.metadata.category != query.category:
                continue
            
            # 标签过滤
            if query.tags:
                if not any(tag in skill.metadata.tags for tag in query.tags):
                    continue
            
            # 评分过滤
            if query.min_rating and skill.metadata.rating < query.min_rating:
                continue
            
            # 作者过滤
            if query.author and skill.metadata.author != query.author:
                continue
            
            # 状态过滤
            if query.status and skill.metadata.status != query.status:
                continue
            
            filtered_skills.append(skill)
        
        # 排序（按评分和下载量）
        filtered_skills.sort(
            key=lambda s: (s.metadata.rating, s.metadata.downloads),
            reverse=True
        )
        
        # 分页
        total = len(filtered_skills)
        start = query.offset
        end = start + query.limit
        paginated_skills = filtered_skills[start:end]
        
        return SkillSearchResult(
            skills=paginated_skills,
            total=total,
            offset=query.offset,
            limit=query.limit
        )
    
    def list_skills(
        self,
        category: Optional[SkillCategory] = None,
        status: Optional[SkillStatus] = None
    ) -> List[Skill]:
        """
        列出技能
        
        Args:
            category: 分类过滤
            status: 状态过滤
            
        Returns:
            技能列表
        """
        skills = list(self._skills.values())
        
        if category:
            skills = [s for s in skills if s.metadata.category == category]
        
        if status:
            skills = [s for s in skills if s.metadata.status == status]
        
        return skills
    
    def add_rating(self, rating: SkillRating) -> bool:
        """
        添加评分
        
        Args:
            rating: 评分对象
            
        Returns:
            是否成功
        """
        # 检查技能是否存在
        if rating.skill_id not in self._skills:
            logger.warning(f"技能不存在: {rating.skill_id}")
            return False
        
        # 设置时间戳
        if not rating.created_at:
            rating.created_at = datetime.now()
        
        # 添加评分
        self._ratings.append(rating)
        self._save_ratings()
        
        # 更新技能平均评分
        self._update_skill_rating(rating.skill_id)
        
        logger.info(f"添加评分: {rating.skill_id} - {rating.rating}星")
        return True
    
    def _update_skill_rating(self, skill_id: str):
        """更新技能平均评分"""
        skill_ratings = [r for r in self._ratings if r.skill_id == skill_id]
        
        if skill_ratings:
            avg_rating = sum(r.rating for r in skill_ratings) / len(skill_ratings)
            self._skills[skill_id].metadata.rating = round(avg_rating, 1)
            self._save_skills()
    
    def get_skill_ratings(self, skill_id: str) -> List[SkillRating]:
        """
        获取技能的所有评分
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            评分列表
        """
        return [r for r in self._ratings if r.skill_id == skill_id]
    
    def increment_downloads(self, skill_id: str):
        """
        增加下载计数
        
        Args:
            skill_id: 技能 ID
        """
        if skill_id in self._skills:
            self._skills[skill_id].metadata.downloads += 1
            self._save_skills()
    
    def update_skill(self, skill_id: str, **updates) -> bool:
        """
        更新技能信息
        
        Args:
            skill_id: 技能 ID
            **updates: 要更新的字段
            
        Returns:
            是否成功
        """
        if skill_id not in self._skills:
            return False
        
        skill = self._skills[skill_id]
        metadata = skill.metadata
        
        # 更新元数据字段
        for key, value in updates.items():
            if hasattr(metadata, key):
                setattr(metadata, key, value)
        
        metadata.updated_at = datetime.now()
        self._save_skills()
        
        logger.info(f"更新技能: {skill_id}")
        return True
    
    def get_stats(self) -> dict:
        """获取统计信息"""
        return {
            'total_skills': len(self._skills),
            'total_ratings': len(self._ratings),
            'categories': {
                category.value: len([
                    s for s in self._skills.values()
                    if s.metadata.category == category
                ])
                for category in SkillCategory
            },
            'avg_rating': (
                sum(s.metadata.rating for s in self._skills.values()) / len(self._skills)
                if self._skills else 0
            )
        }
