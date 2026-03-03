"""
技能安装器 - 负责技能的安装、卸载和更新
"""

import shutil
import logging
from pathlib import Path
from typing import Optional
import subprocess
import sys

from .models import Skill, SkillMetadata

logger = logging.getLogger(__name__)


class SkillInstaller:
    """技能安装器"""
    
    def __init__(self, install_dir: Path):
        """
        初始化安装器
        
        Args:
            install_dir: 技能安装目录
        """
        self.install_dir = install_dir
        self.install_dir.mkdir(parents=True, exist_ok=True)
    
    def install(self, skill: Skill) -> bool:
        """
        安装技能
        
        Args:
            skill: 技能对象
            
        Returns:
            是否成功
        """
        try:
            skill_id = skill.metadata.id
            logger.info(f"开始安装技能: {skill.metadata.name} ({skill_id})")
            
            # 检查是否已安装
            if skill.installed:
                logger.warning(f"技能已安装: {skill_id}")
                return False
            
            # 创建技能目录
            skill_dir = self.install_dir / skill_id
            skill_dir.mkdir(parents=True, exist_ok=True)
            
            # 复制技能文件
            if skill.file_path:
                source_path = Path(skill.file_path)
                if source_path.exists():
                    if source_path.is_file():
                        # 单文件技能
                        dest_path = skill_dir / source_path.name
                        shutil.copy2(source_path, dest_path)
                    else:
                        # 目录技能
                        shutil.copytree(source_path, skill_dir, dirs_exist_ok=True)
                else:
                    logger.error(f"技能文件不存在: {source_path}")
                    return False
            
            # 安装依赖
            if skill.metadata.dependencies:
                if not self._install_dependencies(skill.metadata.dependencies):
                    logger.error(f"安装依赖失败: {skill_id}")
                    return False
            
            # 更新技能状态
            skill.installed = True
            skill.install_path = str(skill_dir)
            
            logger.info(f"技能安装成功: {skill_id}")
            return True
            
        except Exception as e:
            logger.error(f"安装技能失败: {skill.metadata.id}, 错误: {e}")
            return False
    
    def uninstall(self, skill: Skill) -> bool:
        """
        卸载技能
        
        Args:
            skill: 技能对象
            
        Returns:
            是否成功
        """
        try:
            skill_id = skill.metadata.id
            logger.info(f"开始卸载技能: {skill.metadata.name} ({skill_id})")
            
            # 检查是否已安装
            if not skill.installed:
                logger.warning(f"技能未安装: {skill_id}")
                return False
            
            # 删除技能目录
            if skill.install_path:
                install_path = Path(skill.install_path)
                if install_path.exists():
                    shutil.rmtree(install_path)
            
            # 更新技能状态
            skill.installed = False
            skill.install_path = None
            
            logger.info(f"技能卸载成功: {skill_id}")
            return True
            
        except Exception as e:
            logger.error(f"卸载技能失败: {skill.metadata.id}, 错误: {e}")
            return False
    
    def update(self, skill: Skill, new_file_path: str) -> bool:
        """
        更新技能
        
        Args:
            skill: 技能对象
            new_file_path: 新的技能文件路径
            
        Returns:
            是否成功
        """
        try:
            skill_id = skill.metadata.id
            logger.info(f"开始更新技能: {skill.metadata.name} ({skill_id})")
            
            # 先卸载
            if skill.installed:
                if not self.uninstall(skill):
                    return False
            
            # 更新文件路径
            skill.file_path = new_file_path
            
            # 重新安装
            return self.install(skill)
            
        except Exception as e:
            logger.error(f"更新技能失败: {skill.metadata.id}, 错误: {e}")
            return False
    
    def _install_dependencies(self, dependencies: list) -> bool:
        """
        安装依赖
        
        Args:
            dependencies: 依赖列表
            
        Returns:
            是否成功
        """
        try:
            logger.info(f"安装依赖: {dependencies}")
            
            # 使用 pip 安装依赖
            for dep in dependencies:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", dep],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    logger.error(f"安装依赖失败: {dep}, 错误: {result.stderr}")
                    return False
            
            logger.info("依赖安装成功")
            return True
            
        except Exception as e:
            logger.error(f"安装依赖失败: {e}")
            return False
    
    def verify_installation(self, skill: Skill) -> bool:
        """
        验证技能安装
        
        Args:
            skill: 技能对象
            
        Returns:
            是否安装正确
        """
        if not skill.installed or not skill.install_path:
            return False
        
        install_path = Path(skill.install_path)
        return install_path.exists()
