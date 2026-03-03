"""Knowledge Graph Manager - main interface for graph operations."""

from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType
from aios.knowledge_graph.storage.graph_store import GraphStore
from aios.knowledge_graph.extractors.extraction_pipeline import ExtractionPipeline


class KnowledgeGraphManager:
    """知识图谱管理器，提供图谱操作的主要接口"""
    
    def __init__(
        self,
        persist_path: Optional[str] = None,
        auto_save: bool = True,
        enable_extraction: bool = True
    ):
        """
        初始化知识图谱管理器
        
        Args:
            persist_path: 持久化存储路径
            auto_save: 是否自动保存
            enable_extraction: 是否启用知识提取功能
        """
        self.graph_store = GraphStore(persist_path=persist_path)
        self.auto_save = auto_save
        self.enable_extraction = enable_extraction
        
        # 如果启用提取功能，初始化提取管道
        self.extraction_pipeline = None
        if enable_extraction:
            try:
                self.extraction_pipeline = ExtractionPipeline()
            except RuntimeError:
                # spaCy 模型未安装，禁用提取功能
                self.enable_extraction = False
    
    # ========== 实体操作 ==========
    
    def add_entity(self, entity: Entity) -> None:
        """
        添加实体到图谱
        
        Args:
            entity: 实体对象
        """
        self.graph_store.add_entity(entity)
        
        if self.auto_save:
            self.save()
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """
        获取实体
        
        Args:
            entity_id: 实体 ID
            
        Returns:
            实体对象，如果不存在返回 None
        """
        return self.graph_store.get_entity(entity_id)
    
    def update_entity(self, entity_id: str, updates: Dict[str, Any]) -> None:
        """
        更新实体
        
        Args:
            entity_id: 实体 ID
            updates: 更新字段
        """
        self.graph_store.update_entity(entity_id, updates)
        
        if self.auto_save:
            self.save()
    
    def delete_entity(self, entity_id: str) -> None:
        """
        删除实体及其相关关系
        
        Args:
            entity_id: 实体 ID
        """
        self.graph_store.delete_entity(entity_id)
        
        if self.auto_save:
            self.save()
    
    def get_entities_by_type(self, entity_type: EntityType) -> List[Entity]:
        """
        按类型获取实体
        
        Args:
            entity_type: 实体类型
            
        Returns:
            实体列表
        """
        return self.graph_store.get_entities_by_type(entity_type)
    
    # ========== 关系操作 ==========
    
    def add_relation(self, relation: Relation) -> None:
        """
        添加关系到图谱
        
        Args:
            relation: 关系对象
        """
        self.graph_store.add_relation(relation)
        
        if self.auto_save:
            self.save()
    
    def get_relation(self, relation_id: str) -> Optional[Relation]:
        """
        获取关系
        
        Args:
            relation_id: 关系 ID
            
        Returns:
            关系对象，如果不存在返回 None
        """
        return self.graph_store.get_relation(relation_id)
    
    def delete_relation(self, relation_id: str) -> None:
        """
        删除关系
        
        Args:
            relation_id: 关系 ID
        """
        self.graph_store.delete_relation(relation_id)
        
        if self.auto_save:
            self.save()
    
    def get_relations_by_type(self, relation_type: RelationType) -> List[Relation]:
        """
        按类型获取关系
        
        Args:
            relation_type: 关系类型
            
        Returns:
            关系列表
        """
        return self.graph_store.get_relations_by_type(relation_type)
    
    # ========== 图谱查询 ==========
    
    def get_neighbors(
        self,
        entity_id: str,
        relation_type: Optional[RelationType] = None,
        direction: str = "both"
    ) -> List[Entity]:
        """
        获取邻居节点
        
        Args:
            entity_id: 实体 ID
            relation_type: 关系类型过滤（可选）
            direction: 方向 ("in", "out", "both")
            
        Returns:
            邻居实体列表
        """
        return self.graph_store.get_neighbors(entity_id, relation_type, direction)
    
    def find_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5
    ) -> List[List[str]]:
        """
        查找两个节点之间的路径
        
        Args:
            source_id: 源节点 ID
            target_id: 目标节点 ID
            max_depth: 最大深度
            
        Returns:
            路径列表
        """
        return self.graph_store.find_path(source_id, target_id, max_depth)
    
    # ========== 统计信息 ==========
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取图谱统计信息
        
        Returns:
            统计信息字典
        """
        return self.graph_store.get_stats()
    
    # ========== 持久化 ==========
    
    def save(self) -> None:
        """保存图谱到持久化存储"""
        self.graph_store.save()
    
    def load(self) -> None:
        """从持久化存储加载图谱"""
        self.graph_store.load()
    
    # ========== 知识提取 ==========
    
    def extract_from_text(self, text: str) -> Tuple[List[Entity], List[Relation]]:
        """
        从文本中提取知识并添加到图谱
        
        Args:
            text: 输入文本
            
        Returns:
            (实体列表, 关系列表) 元组
        """
        if not self.enable_extraction or not self.extraction_pipeline:
            raise RuntimeError("Knowledge extraction is not enabled")
        
        # 提取实体和关系
        entities, relations = self.extraction_pipeline.extract(text)
        
        # 添加到图谱
        for entity in entities:
            self.add_entity(entity)
        
        for relation in relations:
            try:
                self.add_relation(relation)
            except ValueError:
                # 关系的源或目标实体不存在，跳过
                pass
        
        return entities, relations
    
    def extract_from_texts(self, texts: List[str]) -> List[Tuple[List[Entity], List[Relation]]]:
        """
        从多个文本中批量提取知识
        
        Args:
            texts: 文本列表
            
        Returns:
            每个文本对应的 (实体列表, 关系列表) 元组列表
        """
        if not self.enable_extraction or not self.extraction_pipeline:
            raise RuntimeError("Knowledge extraction is not enabled")
        
        # 批量提取
        results = self.extraction_pipeline.extract_batch(texts)
        
        # 添加到图谱
        for entities, relations in results:
            for entity in entities:
                self.add_entity(entity)
            
            for relation in relations:
                try:
                    self.add_relation(relation)
                except ValueError:
                    pass
        
        return results
    
    # ========== 导入导出 ==========
    
    def to_dict(self) -> Dict[str, Any]:
        """
        导出图谱为字典
        
        Returns:
            图谱字典
        """
        return self.graph_store.to_json()
    
    def from_dict(self, data: Dict[str, Any]) -> None:
        """
        从字典导入图谱
        
        Args:
            data: 图谱字典
        """
        self.graph_store.from_json(data)
        
        if self.auto_save:
            self.save()
    
    def export_to_file(self, file_path: str) -> None:
        """
        导出图谱到文件
        
        Args:
            file_path: 文件路径
        """
        import json
        
        data = self.to_dict()
        
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def import_from_file(self, file_path: str) -> None:
        """
        从文件导入图谱
        
        Args:
            file_path: 文件路径
        """
        import json
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.from_dict(data)
    
    # ========== 清理操作 ==========
    
    def clear(self) -> None:
        """清空图谱"""
        self.graph_store.from_json({"entities": [], "relations": []})
        
        if self.auto_save:
            self.save()
