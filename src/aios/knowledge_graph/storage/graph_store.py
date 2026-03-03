"""Graph storage backend using NetworkX."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
from datetime import datetime
import networkx as nx

from aios.knowledge_graph.core.models import Entity, Relation, EntityType, RelationType


class GraphStore:
    """图存储后端，使用 NetworkX 作为内存图结构"""
    
    def __init__(self, persist_path: Optional[str] = None):
        """
        初始化图存储
        
        Args:
            persist_path: 持久化存储路径（SQLite 数据库）
        """
        self.graph = nx.MultiDiGraph()
        self.persist_path = persist_path
        
        # 索引：实体 ID -> Entity
        self.entity_index: Dict[str, Entity] = {}
        
        # 索引：实体类型 -> Set[实体 ID]
        self.entity_type_index: Dict[EntityType, Set[str]] = {
            entity_type: set() for entity_type in EntityType
        }
        
        # 索引：关系 ID -> Relation
        self.relation_index: Dict[str, Relation] = {}
        
        # 索引：关系类型 -> Set[关系 ID]
        self.relation_type_index: Dict[RelationType, Set[str]] = {
            relation_type: set() for relation_type in RelationType
        }
        
        # 如果提供了持久化路径，尝试加载
        if persist_path:
            self._init_db()
            self.load()
    
    def _init_db(self) -> None:
        """初始化 SQLite 数据库"""
        if not self.persist_path:
            return
        
        Path(self.persist_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.persist_path)
        cursor = conn.cursor()
        
        # 创建实体表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                name TEXT NOT NULL,
                attributes TEXT,
                confidence REAL,
                created_at TEXT,
                updated_at TEXT
            )
        """)
        
        # 创建关系表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS relations (
                id TEXT PRIMARY KEY,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                type TEXT NOT NULL,
                attributes TEXT,
                confidence REAL,
                is_inferred INTEGER,
                created_at TEXT,
                FOREIGN KEY (source_id) REFERENCES entities(id),
                FOREIGN KEY (target_id) REFERENCES entities(id)
            )
        """)
        
        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_entity_type ON entities(type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_relation_type ON relations(type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_relation_source ON relations(source_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_relation_target ON relations(target_id)")
        
        conn.commit()
        conn.close()
    
    def add_entity(self, entity: Entity) -> None:
        """
        添加实体到图谱
        
        Args:
            entity: 实体对象
        """
        # 添加到 NetworkX 图
        self.graph.add_node(
            entity.id,
            entity_type=entity.type.value,
            name=entity.name,
            attributes=entity.attributes,
            confidence=entity.confidence,
            created_at=entity.created_at.isoformat(),
            updated_at=entity.updated_at.isoformat()
        )
        
        # 更新索引
        self.entity_index[entity.id] = entity
        self.entity_type_index[entity.type].add(entity.id)
    
    def add_relation(self, relation: Relation) -> None:
        """
        添加关系到图谱
        
        Args:
            relation: 关系对象
        """
        # 验证源和目标实体存在
        if relation.source_id not in self.entity_index:
            raise ValueError(f"Source entity {relation.source_id} not found")
        if relation.target_id not in self.entity_index:
            raise ValueError(f"Target entity {relation.target_id} not found")
        
        # 添加到 NetworkX 图
        self.graph.add_edge(
            relation.source_id,
            relation.target_id,
            key=relation.id,
            relation_type=relation.type.value,
            attributes=relation.attributes,
            confidence=relation.confidence,
            is_inferred=relation.is_inferred,
            created_at=relation.created_at.isoformat()
        )
        
        # 更新索引
        self.relation_index[relation.id] = relation
        self.relation_type_index[relation.type].add(relation.id)
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """
        获取实体
        
        Args:
            entity_id: 实体 ID
            
        Returns:
            实体对象，如果不存在返回 None
        """
        return self.entity_index.get(entity_id)
    
    def get_relation(self, relation_id: str) -> Optional[Relation]:
        """
        获取关系
        
        Args:
            relation_id: 关系 ID
            
        Returns:
            关系对象，如果不存在返回 None
        """
        return self.relation_index.get(relation_id)
    
    def get_entities_by_type(self, entity_type: EntityType) -> List[Entity]:
        """
        按类型获取实体
        
        Args:
            entity_type: 实体类型
            
        Returns:
            实体列表
        """
        entity_ids = self.entity_type_index.get(entity_type, set())
        return [self.entity_index[eid] for eid in entity_ids]
    
    def get_relations_by_type(self, relation_type: RelationType) -> List[Relation]:
        """
        按类型获取关系
        
        Args:
            relation_type: 关系类型
            
        Returns:
            关系列表
        """
        relation_ids = self.relation_type_index.get(relation_type, set())
        return [self.relation_index[rid] for rid in relation_ids]
    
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
        if entity_id not in self.entity_index:
            return []
        
        neighbors = set()
        
        if direction in ("out", "both"):
            # 出边邻居
            for _, target, data in self.graph.out_edges(entity_id, data=True):
                if relation_type is None or data.get("relation_type") == relation_type.value:
                    neighbors.add(target)
        
        if direction in ("in", "both"):
            # 入边邻居
            for source, _, data in self.graph.in_edges(entity_id, data=True):
                if relation_type is None or data.get("relation_type") == relation_type.value:
                    neighbors.add(source)
        
        return [self.entity_index[nid] for nid in neighbors if nid in self.entity_index]
    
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
            路径列表，每个路径是节点 ID 列表
        """
        if source_id not in self.entity_index or target_id not in self.entity_index:
            return []
        
        try:
            # 使用 NetworkX 的所有简单路径算法
            paths = nx.all_simple_paths(
                self.graph,
                source_id,
                target_id,
                cutoff=max_depth
            )
            return list(paths)
        except nx.NetworkXNoPath:
            return []
    
    def update_entity(self, entity_id: str, updates: Dict[str, Any]) -> None:
        """
        更新实体
        
        Args:
            entity_id: 实体 ID
            updates: 更新字段
        """
        if entity_id not in self.entity_index:
            raise ValueError(f"Entity {entity_id} not found")
        
        entity = self.entity_index[entity_id]
        
        # 更新字段
        if "name" in updates:
            entity.name = updates["name"]
        if "attributes" in updates:
            entity.attributes.update(updates["attributes"])
        if "confidence" in updates:
            entity.confidence = updates["confidence"]
        
        entity.updated_at = datetime.now()
        
        # 更新图节点
        self.graph.nodes[entity_id].update({
            "name": entity.name,
            "attributes": entity.attributes,
            "confidence": entity.confidence,
            "updated_at": entity.updated_at.isoformat()
        })
    
    def delete_entity(self, entity_id: str) -> None:
        """
        删除实体及其相关关系
        
        Args:
            entity_id: 实体 ID
        """
        if entity_id not in self.entity_index:
            return
        
        entity = self.entity_index[entity_id]
        
        # 删除相关的关系
        relations_to_delete = []
        for rel_id, rel in self.relation_index.items():
            if rel.source_id == entity_id or rel.target_id == entity_id:
                relations_to_delete.append(rel_id)
        
        for rel_id in relations_to_delete:
            self.delete_relation(rel_id)
        
        # 从图中删除节点
        self.graph.remove_node(entity_id)
        
        # 从索引中删除
        del self.entity_index[entity_id]
        self.entity_type_index[entity.type].discard(entity_id)
    
    def delete_relation(self, relation_id: str) -> None:
        """
        删除关系
        
        Args:
            relation_id: 关系 ID
        """
        if relation_id not in self.relation_index:
            return
        
        relation = self.relation_index[relation_id]
        
        # 从图中删除边
        self.graph.remove_edge(
            relation.source_id,
            relation.target_id,
            key=relation_id
        )
        
        # 从索引中删除
        del self.relation_index[relation_id]
        self.relation_type_index[relation.type].discard(relation_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取图谱统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "entity_count": len(self.entity_index),
            "relation_count": len(self.relation_index),
            "entity_types": {
                entity_type.value: len(entity_ids)
                for entity_type, entity_ids in self.entity_type_index.items()
                if entity_ids
            },
            "relation_types": {
                relation_type.value: len(relation_ids)
                for relation_type, relation_ids in self.relation_type_index.items()
                if relation_ids
            },
            "isolated_nodes": len(list(nx.isolates(self.graph)))
        }
    
    def save(self) -> None:
        """保存图谱到持久化存储"""
        if not self.persist_path:
            return
        
        conn = sqlite3.connect(self.persist_path)
        cursor = conn.cursor()
        
        # 清空现有数据
        cursor.execute("DELETE FROM relations")
        cursor.execute("DELETE FROM entities")
        
        # 保存实体
        for entity in self.entity_index.values():
            cursor.execute("""
                INSERT INTO entities (id, type, name, attributes, confidence, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                entity.id,
                entity.type.value,
                entity.name,
                json.dumps(entity.attributes),
                entity.confidence,
                entity.created_at.isoformat(),
                entity.updated_at.isoformat()
            ))
        
        # 保存关系
        for relation in self.relation_index.values():
            cursor.execute("""
                INSERT INTO relations (id, source_id, target_id, type, attributes, confidence, is_inferred, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                relation.id,
                relation.source_id,
                relation.target_id,
                relation.type.value,
                json.dumps(relation.attributes),
                relation.confidence,
                1 if relation.is_inferred else 0,
                relation.created_at.isoformat()
            ))
        
        conn.commit()
        conn.close()
    
    def load(self) -> None:
        """从持久化存储加载图谱"""
        if not self.persist_path or not Path(self.persist_path).exists():
            return
        
        conn = sqlite3.connect(self.persist_path)
        cursor = conn.cursor()
        
        # 加载实体
        cursor.execute("SELECT id, type, name, attributes, confidence, created_at, updated_at FROM entities")
        for row in cursor.fetchall():
            entity = Entity(
                id=row[0],
                type=EntityType(row[1]),
                name=row[2],
                attributes=json.loads(row[3]) if row[3] else {},
                confidence=row[4],
                created_at=datetime.fromisoformat(row[5]),
                updated_at=datetime.fromisoformat(row[6])
            )
            self.add_entity(entity)
        
        # 加载关系
        cursor.execute("SELECT id, source_id, target_id, type, attributes, confidence, is_inferred, created_at FROM relations")
        for row in cursor.fetchall():
            relation = Relation(
                id=row[0],
                source_id=row[1],
                target_id=row[2],
                type=RelationType(row[3]),
                attributes=json.loads(row[4]) if row[4] else {},
                confidence=row[5],
                is_inferred=bool(row[6]),
                created_at=datetime.fromisoformat(row[7])
            )
            self.add_relation(relation)
        
        conn.close()
    
    def to_json(self) -> Dict[str, Any]:
        """
        序列化图谱为 JSON
        
        Returns:
            JSON 字典
        """
        return {
            "entities": [entity.to_dict() for entity in self.entity_index.values()],
            "relations": [relation.to_dict() for relation in self.relation_index.values()]
        }
    
    def from_json(self, data: Dict[str, Any]) -> None:
        """
        从 JSON 反序列化图谱
        
        Args:
            data: JSON 字典
        """
        # 清空现有数据
        self.graph.clear()
        self.entity_index.clear()
        self.relation_index.clear()
        for entity_type in EntityType:
            self.entity_type_index[entity_type].clear()
        for relation_type in RelationType:
            self.relation_type_index[relation_type].clear()
        
        # 加载实体
        for entity_data in data.get("entities", []):
            entity = Entity.from_dict(entity_data)
            self.add_entity(entity)
        
        # 加载关系
        for relation_data in data.get("relations", []):
            relation = Relation.from_dict(relation_data)
            self.add_relation(relation)
