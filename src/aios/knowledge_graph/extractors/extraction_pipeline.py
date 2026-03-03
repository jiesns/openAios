"""Knowledge extraction pipeline."""

import asyncio
from typing import List, Dict, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor
import re

from aios.knowledge_graph.core.models import Entity, Relation
from aios.knowledge_graph.extractors.entity_extractor import EntityExtractor
from aios.knowledge_graph.extractors.relation_extractor import RelationExtractor


class ExtractionPipeline:
    """知识提取管道，整合实体和关系提取"""
    
    def __init__(
        self,
        model_name: str = "en_core_web_sm",
        entity_confidence_threshold: float = 0.5,
        relation_confidence_threshold: float = 0.5,
        max_workers: int = 4
    ):
        """
        初始化提取管道
        
        Args:
            model_name: spaCy 模型名称
            entity_confidence_threshold: 实体置信度阈值
            relation_confidence_threshold: 关系置信度阈值
            max_workers: 并发工作线程数
        """
        self.entity_extractor = EntityExtractor(
            model_name=model_name,
            confidence_threshold=entity_confidence_threshold
        )
        self.relation_extractor = RelationExtractor(
            model_name=model_name,
            confidence_threshold=relation_confidence_threshold
        )
        self.max_workers = max_workers
    
    def extract(self, text: str, preprocess: bool = True) -> Tuple[List[Entity], List[Relation]]:
        """
        从文本中提取实体和关系
        
        Args:
            text: 输入文本
            preprocess: 是否预处理文本
            
        Returns:
            (实体列表, 关系列表) 元组
        """
        # 预处理文本
        if preprocess:
            text = self._preprocess_text(text)
        
        # 提取实体
        entities = self.entity_extractor.extract(text)
        
        # 提取关系
        relations = self.relation_extractor.extract(text, entities)
        
        return entities, relations
    
    def extract_batch(
        self,
        texts: List[str],
        preprocess: bool = True
    ) -> List[Tuple[List[Entity], List[Relation]]]:
        """
        批量提取实体和关系
        
        Args:
            texts: 文本列表
            preprocess: 是否预处理文本
            
        Returns:
            每个文本对应的 (实体列表, 关系列表) 元组列表
        """
        # 预处理文本
        if preprocess:
            texts = [self._preprocess_text(text) for text in texts]
        
        # 批量提取实体
        entities_list = self.entity_extractor.extract_batch(texts)
        
        # 批量提取关系
        relations_list = self.relation_extractor.extract_batch(texts, entities_list)
        
        # 组合结果
        results = list(zip(entities_list, relations_list))
        
        return results
    
    async def extract_async(
        self,
        text: str,
        preprocess: bool = True
    ) -> Tuple[List[Entity], List[Relation]]:
        """
        异步提取实体和关系
        
        Args:
            text: 输入文本
            preprocess: 是否预处理文本
            
        Returns:
            (实体列表, 关系列表) 元组
        """
        loop = asyncio.get_event_loop()
        
        # 在线程池中执行同步提取
        with ThreadPoolExecutor(max_workers=1) as executor:
            result = await loop.run_in_executor(
                executor,
                self.extract,
                text,
                preprocess
            )
        
        return result
    
    async def extract_batch_async(
        self,
        texts: List[str],
        preprocess: bool = True
    ) -> List[Tuple[List[Entity], List[Relation]]]:
        """
        异步批量提取实体和关系
        
        Args:
            texts: 文本列表
            preprocess: 是否预处理文本
            
        Returns:
            每个文本对应的 (实体列表, 关系列表) 元组列表
        """
        loop = asyncio.get_event_loop()
        
        # 将文本分批处理
        batch_size = max(1, len(texts) // self.max_workers)
        batches = [
            texts[i:i + batch_size]
            for i in range(0, len(texts), batch_size)
        ]
        
        # 并发处理每个批次
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            tasks = [
                loop.run_in_executor(
                    executor,
                    self.extract_batch,
                    batch,
                    preprocess
                )
                for batch in batches
            ]
            
            batch_results = await asyncio.gather(*tasks)
        
        # 合并结果
        results = []
        for batch_result in batch_results:
            results.extend(batch_result)
        
        return results
    
    def _preprocess_text(self, text: str) -> str:
        """
        预处理文本
        
        Args:
            text: 原始文本
            
        Returns:
            预处理后的文本
        """
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留基本标点）
        text = re.sub(r'[^\w\s.,!?;:()\-\'\"]+', '', text)
        
        # 去除首尾空白
        text = text.strip()
        
        return text
    
    def extract_from_documents(
        self,
        documents: List[Dict[str, Any]],
        text_field: str = "text",
        preprocess: bool = True
    ) -> List[Dict[str, Any]]:
        """
        从文档列表中提取知识
        
        Args:
            documents: 文档列表，每个文档是一个字典
            text_field: 文本字段名
            preprocess: 是否预处理文本
            
        Returns:
            包含提取结果的文档列表
        """
        results = []
        
        for doc in documents:
            if text_field not in doc:
                continue
            
            text = doc[text_field]
            entities, relations = self.extract(text, preprocess=preprocess)
            
            result = {
                **doc,
                "entities": [e.to_dict() for e in entities],
                "relations": [r.to_dict() for r in relations],
                "entity_count": len(entities),
                "relation_count": len(relations)
            }
            
            results.append(result)
        
        return results
    
    async def extract_from_documents_async(
        self,
        documents: List[Dict[str, Any]],
        text_field: str = "text",
        preprocess: bool = True
    ) -> List[Dict[str, Any]]:
        """
        异步从文档列表中提取知识
        
        Args:
            documents: 文档列表
            text_field: 文本字段名
            preprocess: 是否预处理文本
            
        Returns:
            包含提取结果的文档列表
        """
        # 提取所有文本
        texts = [doc.get(text_field, "") for doc in documents]
        
        # 批量异步提取
        extraction_results = await self.extract_batch_async(texts, preprocess=preprocess)
        
        # 组合结果
        results = []
        for doc, (entities, relations) in zip(documents, extraction_results):
            result = {
                **doc,
                "entities": [e.to_dict() for e in entities],
                "relations": [r.to_dict() for r in relations],
                "entity_count": len(entities),
                "relation_count": len(relations)
            }
            results.append(result)
        
        return results
    
    def get_statistics(
        self,
        entities: List[Entity],
        relations: List[Relation]
    ) -> Dict[str, Any]:
        """
        获取提取统计信息
        
        Args:
            entities: 实体列表
            relations: 关系列表
            
        Returns:
            统计信息字典
        """
        from collections import Counter
        
        entity_types = Counter(e.type.value for e in entities)
        relation_types = Counter(r.type.value for r in relations)
        
        avg_entity_confidence = sum(e.confidence for e in entities) / len(entities) if entities else 0.0
        avg_relation_confidence = sum(r.confidence for r in relations) / len(relations) if relations else 0.0
        
        return {
            "entity_count": len(entities),
            "relation_count": len(relations),
            "entity_types": dict(entity_types),
            "relation_types": dict(relation_types),
            "avg_entity_confidence": avg_entity_confidence,
            "avg_relation_confidence": avg_relation_confidence,
            "unique_entity_types": len(entity_types),
            "unique_relation_types": len(relation_types)
        }
