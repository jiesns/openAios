"""Entity extractor using spaCy NLP."""

from typing import List, Dict, Any, Optional, Set
from collections import defaultdict
import spacy
from spacy.tokens import Doc

from aios.knowledge_graph.core.models import Entity, EntityType


class EntityExtractor:
    """实体提取器，使用 spaCy 进行命名实体识别"""
    
    # spaCy 实体类型到我们的 EntityType 的映射
    ENTITY_TYPE_MAPPING = {
        "PERSON": EntityType.PERSON,
        "ORG": EntityType.ORGANIZATION,
        "GPE": EntityType.ORGANIZATION,  # 地缘政治实体映射到组织
        "PRODUCT": EntityType.PROJECT,
        "WORK_OF_ART": EntityType.PROJECT,
        "EVENT": EntityType.EVENT,
        "LAW": EntityType.CONCEPT,
        "LANGUAGE": EntityType.TECHNOLOGY,
        "NORP": EntityType.CONCEPT,  # 国籍、宗教、政治团体
    }
    
    def __init__(self, model_name: str = "en_core_web_sm", confidence_threshold: float = 0.5):
        """
        初始化实体提取器
        
        Args:
            model_name: spaCy 模型名称
            confidence_threshold: 置信度阈值，低于此值的实体将被过滤
        """
        self.confidence_threshold = confidence_threshold
        self.model_name = model_name
        
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            # 如果模型未安装，提供友好的错误信息
            raise RuntimeError(
                f"spaCy model '{model_name}' not found. "
                f"Please install it using: python -m spacy download {model_name}"
            )
    
    def extract(self, text: str) -> List[Entity]:
        """
        从文本中提取实体
        
        Args:
            text: 输入文本
            
        Returns:
            提取的实体列表
        """
        # 使用 spaCy 处理文本
        doc = self.nlp(text)
        
        # 提取实体
        entities = []
        seen_entities: Dict[str, Entity] = {}  # 用于去重
        
        for ent in doc.ents:
            # 映射实体类型
            entity_type = self._map_entity_type(ent.label_)
            if entity_type is None:
                continue
            
            # 计算置信度
            confidence = self._calculate_confidence(ent, doc)
            if confidence < self.confidence_threshold:
                continue
            
            # 提取属性
            attributes = self._extract_attributes(ent, doc)
            
            # 创建实体
            entity_name = ent.text.strip()
            entity_key = f"{entity_type.value}:{entity_name.lower()}"
            
            if entity_key in seen_entities:
                # 合并重复实体
                existing = seen_entities[entity_key]
                existing.confidence = max(existing.confidence, confidence)
                existing.attributes.update(attributes)
            else:
                entity = Entity(
                    id=Entity.generate_id(),
                    type=entity_type,
                    name=entity_name,
                    attributes=attributes,
                    confidence=confidence
                )
                seen_entities[entity_key] = entity
                entities.append(entity)
        
        return entities
    
    def _map_entity_type(self, spacy_label: str) -> Optional[EntityType]:
        """
        将 spaCy 实体标签映射到我们的 EntityType
        
        Args:
            spacy_label: spaCy 实体标签
            
        Returns:
            对应的 EntityType，如果无法映射则返回 None
        """
        return self.ENTITY_TYPE_MAPPING.get(spacy_label)
    
    def _calculate_confidence(self, ent, doc: Doc) -> float:
        """
        计算实体的置信度
        
        Args:
            ent: spaCy 实体
            doc: spaCy 文档
            
        Returns:
            置信度分数 (0.0-1.0)
        """
        # 基础置信度
        base_confidence = 0.7
        
        # 根据实体长度调整（更长的实体通常更可靠）
        length_bonus = min(0.1, len(ent.text.split()) * 0.03)
        
        # 根据实体是否为专有名词调整
        proper_noun_bonus = 0.1 if any(token.pos_ == "PROPN" for token in ent) else 0.0
        
        # 根据实体是否在句子开头调整（句首大写可能不可靠）
        start_penalty = -0.1 if ent.start == 0 else 0.0
        
        confidence = base_confidence + length_bonus + proper_noun_bonus + start_penalty
        
        return max(0.0, min(1.0, confidence))
    
    def _extract_attributes(self, ent, doc: Doc) -> Dict[str, Any]:
        """
        提取实体的属性
        
        Args:
            ent: spaCy 实体
            doc: spaCy 文档
            
        Returns:
            属性字典
        """
        attributes = {
            "original_label": ent.label_,
            "start_char": ent.start_char,
            "end_char": ent.end_char,
        }
        
        # 提取实体的词性标注
        pos_tags = [token.pos_ for token in ent]
        if pos_tags:
            attributes["pos_tags"] = pos_tags
        
        # 提取实体的依存关系
        dep_tags = [token.dep_ for token in ent]
        if dep_tags:
            attributes["dep_tags"] = dep_tags
        
        return attributes
    
    def extract_batch(self, texts: List[str]) -> List[List[Entity]]:
        """
        批量提取实体
        
        Args:
            texts: 文本列表
            
        Returns:
            每个文本对应的实体列表
        """
        results = []
        for doc in self.nlp.pipe(texts):
            entities = []
            seen_entities: Dict[str, Entity] = {}
            
            for ent in doc.ents:
                entity_type = self._map_entity_type(ent.label_)
                if entity_type is None:
                    continue
                
                confidence = self._calculate_confidence(ent, doc)
                if confidence < self.confidence_threshold:
                    continue
                
                attributes = self._extract_attributes(ent, doc)
                entity_name = ent.text.strip()
                entity_key = f"{entity_type.value}:{entity_name.lower()}"
                
                if entity_key in seen_entities:
                    existing = seen_entities[entity_key]
                    existing.confidence = max(existing.confidence, confidence)
                    existing.attributes.update(attributes)
                else:
                    entity = Entity(
                        id=Entity.generate_id(),
                        type=entity_type,
                        name=entity_name,
                        attributes=attributes,
                        confidence=confidence
                    )
                    seen_entities[entity_key] = entity
                    entities.append(entity)
            
            results.append(entities)
        
        return results
