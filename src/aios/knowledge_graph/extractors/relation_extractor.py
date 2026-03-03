"""Relation extractor using dependency parsing."""

from typing import List, Dict, Any, Optional, Tuple
import spacy
from spacy.tokens import Doc, Token

from aios.knowledge_graph.core.models import Entity, Relation, RelationType


class RelationExtractor:
    """关系提取器，使用依存句法分析提取实体间关系"""
    
    # 依存关系模式到关系类型的映射
    DEPENDENCY_PATTERNS = {
        # 所属关系
        ("nsubj", "poss"): RelationType.BELONGS_TO,
        ("poss",): RelationType.BELONGS_TO,
        
        # 依赖关系
        ("prep_on", "prep_upon"): RelationType.DEPENDS_ON,
        ("prep_with",): RelationType.USES,
        
        # 创建关系
        ("agent", "nsubjpass"): RelationType.CREATED_BY,
        
        # 工作关系
        ("prep_at", "prep_for"): RelationType.WORKS_ON,
        
        # 包含关系
        ("prep_in", "prep_inside"): RelationType.CONTAINS,
        
        # 相关关系（默认）
        ("conj", "appos"): RelationType.RELATED_TO,
    }
    
    # 动词到关系类型的映射
    VERB_PATTERNS = {
        "create": RelationType.CREATED_BY,
        "build": RelationType.CREATED_BY,
        "develop": RelationType.CREATED_BY,
        "make": RelationType.CREATED_BY,
        
        "use": RelationType.USES,
        "utilize": RelationType.USES,
        "employ": RelationType.USES,
        
        "work": RelationType.WORKS_ON,
        "manage": RelationType.WORKS_ON,
        
        "contain": RelationType.CONTAINS,
        "include": RelationType.CONTAINS,
        
        "depend": RelationType.DEPENDS_ON,
        "rely": RelationType.DEPENDS_ON,
        
        "belong": RelationType.BELONGS_TO,
        "own": RelationType.BELONGS_TO,
    }
    
    def __init__(self, model_name: str = "en_core_web_sm", confidence_threshold: float = 0.5):
        """
        初始化关系提取器
        
        Args:
            model_name: spaCy 模型名称
            confidence_threshold: 置信度阈值
        """
        self.confidence_threshold = confidence_threshold
        self.model_name = model_name
        
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            raise RuntimeError(
                f"spaCy model '{model_name}' not found. "
                f"Please install it using: python -m spacy download {model_name}"
            )
    
    def extract(self, text: str, entities: List[Entity]) -> List[Relation]:
        """
        从文本中提取实体间的关系
        
        Args:
            text: 输入文本
            entities: 已提取的实体列表
            
        Returns:
            提取的关系列表
        """
        if not entities:
            return []
        
        # 处理文本
        doc = self.nlp(text)
        
        # 创建实体位置索引
        entity_spans = self._create_entity_spans(entities, doc)
        
        # 提取关系
        relations = []
        seen_relations = set()
        
        # 基于依存句法分析提取关系
        for token in doc:
            for entity1, span1 in entity_spans:
                for entity2, span2 in entity_spans:
                    if entity1.id == entity2.id:
                        continue
                    
                    # 检查是否在同一句子中
                    if span1.sent != span2.sent:
                        continue
                    
                    # 尝试提取关系
                    relation_type, confidence = self._extract_relation(
                        token, span1, span2, doc
                    )
                    
                    if relation_type and confidence >= self.confidence_threshold:
                        relation_key = (entity1.id, entity2.id, relation_type.value)
                        if relation_key not in seen_relations:
                            # 获取文本范围
                            start_char = span1.start_char if hasattr(span1, 'start_char') else span1.idx
                            end_char = span2.end_char if hasattr(span2, 'end_char') else (span2.idx + len(span2.text))
                            
                            relation = Relation(
                                id=Relation.generate_id(),
                                source_id=entity1.id,
                                target_id=entity2.id,
                                type=relation_type,
                                confidence=confidence,
                                attributes={
                                    "text": text[start_char:end_char],
                                    "sentence": span1.sent.text
                                }
                            )
                            relations.append(relation)
                            seen_relations.add(relation_key)
        
        return relations
    
    def _create_entity_spans(
        self, entities: List[Entity], doc: Doc
    ) -> List[Tuple[Entity, Any]]:
        """
        创建实体的文本跨度映射
        
        Args:
            entities: 实体列表
            doc: spaCy 文档
            
        Returns:
            (实体, 文本跨度) 元组列表
        """
        entity_spans = []
        
        for entity in entities:
            # 在文档中查找实体
            for ent in doc.ents:
                if ent.text.strip().lower() == entity.name.lower():
                    entity_spans.append((entity, ent))
                    break
            else:
                # 如果在命名实体中找不到，尝试在文本中查找
                for token in doc:
                    if token.text.lower() == entity.name.lower():
                        entity_spans.append((entity, token))
                        break
        
        return entity_spans
    
    def _extract_relation(
        self, token: Token, span1: Any, span2: Any, doc: Doc
    ) -> Tuple[Optional[RelationType], float]:
        """
        从依存关系中提取关系类型
        
        Args:
            token: 当前 token
            span1: 第一个实体的跨度
            span2: 第二个实体的跨度
            doc: spaCy 文档
            
        Returns:
            (关系类型, 置信度) 元组
        """
        # 获取实体的根 token
        root1 = span1.root if hasattr(span1, 'root') else span1
        root2 = span2.root if hasattr(span2, 'root') else span2
        
        # 检查直接依存关系
        if root1.head == root2 or root2.head == root1:
            dep = root1.dep_ if root1.head == root2 else root2.dep_
            relation_type = self._map_dependency_to_relation(dep)
            if relation_type:
                return relation_type, 0.8
        
        # 检查通过动词连接的关系
        if root1.head == root2.head and root1.head.pos_ == "VERB":
            verb = root1.head.lemma_.lower()
            relation_type = self.VERB_PATTERNS.get(verb)
            if relation_type:
                return relation_type, 0.75
        
        # 检查介词短语
        for prep in doc:
            if prep.pos_ == "ADP":  # 介词
                if (prep.head == root1 and any(child == root2 for child in prep.children)) or \
                   (prep.head == root2 and any(child == root1 for child in prep.children)):
                    relation_type = self._map_preposition_to_relation(prep.text.lower())
                    if relation_type:
                        return relation_type, 0.7
        
        # 检查并列关系
        if root1.dep_ == "conj" and root1.head == root2:
            return RelationType.RELATED_TO, 0.6
        
        # 检查同位语关系
        if root1.dep_ == "appos" and root1.head == root2:
            return RelationType.RELATED_TO, 0.65
        
        return None, 0.0
    
    def _map_dependency_to_relation(self, dep: str) -> Optional[RelationType]:
        """
        将依存关系映射到关系类型
        
        Args:
            dep: 依存关系标签
            
        Returns:
            关系类型或 None
        """
        for patterns, relation_type in self.DEPENDENCY_PATTERNS.items():
            if dep in patterns:
                return relation_type
        return None
    
    def _map_preposition_to_relation(self, prep: str) -> Optional[RelationType]:
        """
        将介词映射到关系类型
        
        Args:
            prep: 介词
            
        Returns:
            关系类型或 None
        """
        prep_mapping = {
            "at": RelationType.WORKS_ON,
            "for": RelationType.WORKS_ON,
            "in": RelationType.CONTAINS,
            "of": RelationType.BELONGS_TO,
            "with": RelationType.USES,
            "on": RelationType.DEPENDS_ON,
        }
        return prep_mapping.get(prep)
    
    def extract_batch(
        self, texts: List[str], entities_list: List[List[Entity]]
    ) -> List[List[Relation]]:
        """
        批量提取关系
        
        Args:
            texts: 文本列表
            entities_list: 每个文本对应的实体列表
            
        Returns:
            每个文本对应的关系列表
        """
        if len(texts) != len(entities_list):
            raise ValueError("texts and entities_list must have the same length")
        
        results = []
        for text, entities in zip(texts, entities_list):
            relations = self.extract(text, entities)
            results.append(relations)
        
        return results
