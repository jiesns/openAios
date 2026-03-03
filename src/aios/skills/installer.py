"""
AIOS v2 技能安装器

提供技能下载、安装和依赖管理功能。
"""

import logging
import shutil
from pathlib import Path
from typing import List, Optional, Set
from datetime import datetime

from .models import Skill, SkillMetadata
from .registry import SkillRegistry


logger = logging.getLogger(__name__)


class SkillInstaller:
    """
    技能安装器
    
    负责技能的下载、安装、更新和卸载。
    """
    
    def __init__(
        self,
        registry: SkillRegistry,
        install_dir: Path
    ):
        """
        初始化技能安装器
        
        Args:
            registry: 技能注册表
            install_dir: 安装目录
        """
        self.registry = registry
        self.install_dir = Path(install_dir)
        
        # 确保安装目录存在
        self.install_dir.mkdir(parents=True, exist_ok=True)
        
        # 已安装技能缓存
        self._installed_skills: Set[str] = set()
        self._load_installed()
        
        logger.info(f"技能安装器已初始化: {self.install_dir}")
    
    def _load_installed(self) -> None:
        """加载已安装技能列表"""
        try:
            for skill_dir in self.install_dir.iterdir():
                if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                    self._installed_skills.add(skill_dir.name)
            
            logger.info(f"已安装 {len(self._installed_skills)} 个技能")
            
        except Exception as e:
            logger.error(f"加载已安装技能失败: {e}", exc_info=True)
    
    async def install(
        self,
        skill_id: str,
        force: bool = False
    ) -> bool:
        """
        安装技能
        
        Args:
            skill_id: 技能 ID
            force: 是否强制重新安装
            
        Returns:
            是否安装成功
        """
        try:
            # 检查是否已安装
            if skill_id in self._installed_skills and not force:
                logger.info(f"技能已安装: {skill_id}")
                return True
            
            # 获取技能元数据
            metadata = await self.registry.get_skill(skill_id)
            if not metadata:
                logger.error(f"技能不存在: {skill_id}")
                return False
            
            logger.info(f"开始安装技能: {metadata.name} ({skill_id})")
            
            # 检查依赖
            if metadata.dependencies:
                logger.info(f"检查依赖: {metadata.dependencies}")
                if not await self._install_dependencies(metadata.dependencies):
                    logger.error("依赖安装失败")
                    return False
            
            # 下载技能
            skill = await self._download_skill(skill_id)
            if not skill:
                logger.error("下载技能失败")
                return False
            
            # 安装技能文件
            if not await self._install_skill_files(skill):
                logger.error("安装技能文件失败")
                return False
            
            # 更新已安装列表
            self._installed_skills.add(skill_id)
            
            # 增加下载计数
            await self.registry.increment_downloads(skill_id)
            
            logger.info(f"技能安装成功: {metadata.name}")
            return True
            
        except Exception as e:
            logger.error(f"安装技能失败: {e}", exc_info=True)
            return False
    
    async def _install_dependencies(self, dependencies: List[str]) -> bool:
        """
        安装依赖
        
        Args:
            dependencies: 依赖技能 ID 列表
            
        Returns:
            是否全部安装成功
        """
        try:
            for dep_id in dependencies:
                # 检查循环依赖
                if dep_id in self._installing:
                    logger.error(f"检测到循环依赖: {dep_id}")
                    return False
                
                # 递归安装
                if not await self.install(dep_id):
                    logger.error(f"依赖安装失败: {dep_id}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"安装依赖失败: {e}", exc_info=True)
            return False
    
    # 用于检测循环依赖
    _installing: Set[str] = set()
    
    async def _download_from_remote(self, skill_id: str, metadata) -> Optional[Skill]:
        """
        从远程仓库下载技能
        
        Args:
            skill_id: 技能 ID
            metadata: 技能元数据
            
        Returns:
            技能对象，如果失败则返回 None
        """
        try:
            import aiohttp
        except ImportError:
            logger.debug("aiohttp 未安装，跳过远程下载")
            return None
        
        try:
            # 构建下载 URL
            download_url = f"{self.registry.base_url}/skills/{skill_id}/download"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(download_url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    if response.status != 200:
                        logger.warning(f"远程下载失败: HTTP {response.status}")
                        return None
                    
                    skill_data = await response.json()
            
            # 创建技能目录
            skill_dir = self.install_dir / skill_id
            skill_dir.mkdir(parents=True, exist_ok=True)
            
            # 保存 SKILL.md
            content = skill_data.get('content', f"# {metadata.name}\n\n{metadata.description}")
            (skill_dir / "SKILL.md").write_text(content, encoding='utf-8')
            
            # 保存代码文件
            files = {}
            for filename, file_content in skill_data.get('files', {}).items():
                file_path = skill_dir / filename
                file_path.write_text(file_content, encoding='utf-8')
                files[filename] = file_content
            
            logger.info(f"✅ 从远程下载技能成功: {skill_id}")
            
            # 创建技能对象
            return Skill(
                metadata=metadata,
                content=content,
                files=files
            )
            
        except aiohttp.ClientError as e:
            logger.debug(f"网络错误: {e}")
            return None
        except Exception as e:
            logger.warning(f"下载技能时出错: {e}")
            return None
    
    async def _download_skill(self, skill_id: str) -> Optional[Skill]:
        """
        下载技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            技能对象，如果失败则返回 None
        """
        try:
            # 获取元数据
            metadata = await self.registry.get_skill(skill_id)
            if not metadata:
                return None
            
            # 从远程仓库下载技能
            logger.info(f"开始下载技能: {skill_id}")
            
            # 尝试从远程下载
            skill = await self._download_from_remote(skill_id, metadata)
            if skill:
                return skill
            
            # 降级：创建基础技能对象
            logger.warning(f"无法从远程下载，使用基础技能对象: {skill_id}")
            skill = Skill(
                metadata=metadata,
                content=f"# {metadata.name}\n\n{metadata.description}",
                files={}
            )
            
            return skill
            
        except Exception as e:
            logger.error(f"下载技能失败: {e}", exc_info=True)
            return None
    
    async def _install_skill_files(self, skill: Skill) -> bool:
        """
        安装技能文件
        
        Args:
            skill: 技能对象
            
        Returns:
            是否安装成功
        """
        try:
            skill_dir = self.install_dir / skill.id
            
            # 如果目录已存在，先删除
            if skill_dir.exists():
                shutil.rmtree(skill_dir)
            
            # 创建技能目录
            skill_dir.mkdir(parents=True, exist_ok=True)
            
            # 写入 SKILL.md
            skill_file = skill_dir / "SKILL.md"
            skill_file.write_text(skill.content, encoding="utf-8")
            
            # 写入其他文件
            for file_name, content in skill.files.items():
                file_path = skill_dir / file_name
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content, encoding="utf-8")
            
            logger.info(f"技能文件已安装: {skill_dir}")
            return True
            
        except Exception as e:
            logger.error(f"安装技能文件失败: {e}", exc_info=True)
            return False
    
    async def uninstall(self, skill_id: str) -> bool:
        """
        卸载技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否卸载成功
        """
        try:
            if skill_id not in self._installed_skills:
                logger.warning(f"技能未安装: {skill_id}")
                return False
            
            skill_dir = self.install_dir / skill_id
            
            if skill_dir.exists():
                shutil.rmtree(skill_dir)
            
            self._installed_skills.remove(skill_id)
            
            logger.info(f"技能已卸载: {skill_id}")
            return True
            
        except Exception as e:
            logger.error(f"卸载技能失败: {e}", exc_info=True)
            return False
    
    async def update(self, skill_id: str) -> bool:
        """
        更新技能
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否更新成功
        """
        try:
            if skill_id not in self._installed_skills:
                logger.error(f"技能未安装: {skill_id}")
                return False
            
            logger.info(f"更新技能: {skill_id}")
            
            # 强制重新安装
            return await self.install(skill_id, force=True)
            
        except Exception as e:
            logger.error(f"更新技能失败: {e}", exc_info=True)
            return False
    
    def is_installed(self, skill_id: str) -> bool:
        """
        检查技能是否已安装
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            是否已安装
        """
        return skill_id in self._installed_skills
    
    def list_installed(self) -> List[str]:
        """
        列出已安装的技能
        
        Returns:
            技能 ID 列表
        """
        return list(self._installed_skills)
    
    def get_install_path(self, skill_id: str) -> Optional[Path]:
        """
        获取技能安装路径
        
        Args:
            skill_id: 技能 ID
            
        Returns:
            安装路径，如果未安装则返回 None
        """
        if skill_id not in self._installed_skills:
            return None
        
        return self.install_dir / skill_id
    
    def __repr__(self) -> str:
        return f"SkillInstaller(installed={len(self._installed_skills)}, dir={self.install_dir})"
