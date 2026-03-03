"""
技能管理器 - 统一的技能管理接口
"""

import logging
from pathlib import Path
from typing import List, Optional

from .models import (
    Skill,
    SkillMetadata,
    SkillRating,
    SkillSearchQuery,
    SkillSearchResult,
    SkillCategory,
    SkillStatus,
)
from .registry import SkillRegistry
from .installer import SkillInstaller

logger = logging.getLogger(__name__)


class SkillManager:
    """技能管理器"""
    
    def __init__(self, registry_path: Path, install_dir: Path):
        """
        初始化管理器
        
        Args:
            registry_path: 注册表数据目录
            install_dir: 技能安装目录
        """
        self.registry = SkillRegistry(registry_path)
        self.installer = SkillInstaller(install_dir)
    
    def register_skill(
        self,
        metadata: SkillMetadata,
        file_path: Optional[str] = None
    ) -> Skill:
        """
        注册技能
        
        Args:
            metadata: 技能元数据
            file_path: 技能文件路径
            
        Returns:
            注册的技能
        """
        return self.registry.register_skill(metadata, file_path)
    
    def unregister_skill(self, skill_id: str) -> bool:
        """
        注销技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        # 先卸载
        skill = self.registry.get_skill(skill_id)
        if skill and skill.installed:
            self.installer.uninstall(skill)
        
        # 再注销
        return self.registry.unregister_skill(skill_id)
    
    def install_skill(self, skill_id: str) -> bool:
        """
        安装技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        skill = self.registry.get_skill(skill_id)
        if not skill:
            logger.error(f"技能不存在: {skill_id}")
            return False
        
        # 安装
        success = self.installer.install(skill)
        
        if success:
            # 增加下载计数
            self.registry.increment_downloads(skill_id)
        
        return success
    
    def uninstall_skill(self, skill_id: str) -> bool:
        """
        卸载技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否成功
        """
        skill = self.registry.get_skill(skill_id)
        if not skill:
            logger.error(f"技能不存在: {skill_id}")
            return False
        
        return self.installer.uninstall(skill)
    
    def update_skill(self, skill_id: str, new_file_path: str) -> bool:
        """
        更新技能
        
        Args:
            skill_id: 技能 ID
            new_file_path: 新的技能文件路径
            
        Returns:
            是否成功
        """
        skill = self.registry.get_skill(skill_id)
        if not skill:
            logger.error(f"技能不存在: {skill_id}")
            return False
        
        return self.installer.update(skill, new_file_path)
    
    def search_skills(self, query: SkillSearchQuery) -> SkillSearchResult:
        """
        搜索技能
        
        Args:
            query: 搜索查询
            
        Returns:
            搜索结果
        """
        return self.registry.search_skills(query)
    
    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """
        获取技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            技能对象或 None
        """
        return self.registry.get_skill(skill_id)
    
    def list_skills(
        self,
        category: Optional[SkillCategory] = None,
        status: Optional[SkillStatus] = None,
        installed_only: bool = False
    ) -> List[Skill]:
        """
        列出技能
        
        Args:
            category: 分类过滤
            status: 状态过滤
            installed_only: 只列出已安装的
            
        Returns:
            技能列表
        """
        skills = self.registry.list_skills(category, status)
        
        if installed_only:
            skills = [s for s in skills if s.installed]
        
        return skills
    
    def add_rating(self, rating: SkillRating) -> bool:
        """
        添加评分
        
        Args:
            rating: 评分对象
            
        Returns:
            是否成功
        """
        return self.registry.add_rating(rating)
    
    def get_skill_ratings(self, skill_id: str) -> List[SkillRating]:
        """
        获取技能评分
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            评分列表
        """
        return self.registry.get_skill_ratings(skill_id)
    
    def get_stats(self) -> dict:
        """获取统计信息"""
        registry_stats = self.registry.get_stats()
        
        # 添加安装统计
        all_skills = self.registry.list_skills()
        installed_count = sum(1 for s in all_skills if s.installed)
        
        return {
            **registry_stats,
            'installed_skills': installed_count,
            'install_rate': (
                installed_count / len(all_skills)
                if all_skills else 0
            )
        }
    
    def verify_skill(self, skill_id: str) -> bool:
        """
        验证技能安装
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否安装正确
        """
        skill = self.registry.get_skill(skill_id)
        if not skill:
            return False
        
        return self.installer.verify_installation(skill)
