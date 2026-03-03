"""
AIOS v2 记忆系统

提供短期记忆、长期记忆和情景记忆的统一管理。
支持向量检索和 BM25 混合搜索。
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json

from .bm25_index import BM25Index


logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """记忆类型"""
    SHORT_TERM = "short_term"  # 短期记忆（会话内）
    LONG_TERM = "long_term"    # 长期记忆（持久化）
    EPISODIC = "episodic"      # 情景记忆（事件序列）


@dataclass
class Memory:
    """记忆数据类"""
    id: str
    type: MemoryType
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    timestamp: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    last_access: Optional[datetime] = None
    importance: float = 0.5  # 0-1，重要性评分
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "type": self.type.value,
            "content": self.content,
            "metadata": self.metadata,
            "embedding": self.embedding,
            "timestamp": self.timestamp.isoformat(),
            "access_count": self.access_count,
            "last_access": self.last_access.isoformat() if self.last_access else None,
            "importance": self.importance
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Memory":
        """从字典创建"""
        return cls(
            id=data["id"],
            type=MemoryType(data["type"]),
            content=data["content"],
            metadata=data.get("metadata", {}),
            embedding=data.get("embedding"),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            access_count=data.get("access_count", 0),
            last_access=datetime.fromisoformat(data["last_access"]) if data.get("last_access") else None,
            importance=data.get("importance", 0.5)
        )


@dataclass
class SearchResult:
    """搜索结果"""
    memory: Memory
    score: float
    rank: int


class MemorySystem:
    """
    记忆系统
    
    管理短期、长期和情景记忆，支持混合检索。
    """
    
    def __init__(
        self,
        agent_id: str,
        embedding_model: Optional[Any] = None,
        vector_db: Optional[Any] = None,
        similarity_threshold: float = 0.7,
        hybrid_weights: Optional[Dict[str, float]] = None
    ):
        """
        初始化记忆系统
        
        Args:
            agent_id: 代理 ID
            embedding_model: 嵌入模型
            vector_db: 向量数据库
            similarity_threshold: 相似度阈值
            hybrid_weights: 混合搜索权重
        """
        self.agent_id = agent_id
        self.embedding_model = embedding_model
        self.vector_db = vector_db
        self.similarity_threshold = similarity_threshold
        self.hybrid_weights = hybrid_weights or {"vector": 0.7, "bm25": 0.3}
        
        # 短期记忆（内存）
        self._short_term: Dict[str, Memory] = {}
        self._short_term_limit = 100  # 最大短期记忆数
        
        # BM25 索引
        self._bm25_index = BM25Index()
        
        # 情景记忆（事件序列）
        self._episodes: List[Memory] = []
        self._episode_limit = 1000
        
        # Markdown 记忆（新增）
        from .markdown_memory import MarkdownMemory
        from pathlib import Path
        workspace_path = Path("./workspace") / agent_id
        self._markdown_memory = MarkdownMemory(workspace_path, agent_id)
        
        # 锁
        self._lock = asyncio.Lock()
    
    async def add_memory(
        self,
        content: str,
        memory_type: MemoryType = MemoryType.SHORT_TERM,
        metadata: Optional[Dict[str, Any]] = None,
        importance: float = 0.5
    ) -> Memory:
        """
        添加记忆
        
        Args:
            content: 记忆内容
            memory_type: 记忆类型
            metadata: 元数据
            importance: 重要性评分
            
        Returns:
            记忆对象
        """
        async with self._lock:
            # 生成记忆 ID
            memory_id = f"{self.agent_id}_{memory_type.value}_{datetime.now().timestamp()}"
            
            # 生成嵌入向量
            embedding = None
            if self.embedding_model:
                try:
                    embedding = await self._generate_embedding(content)
                except Exception as e:
                    logger.error(f"生成嵌入向量失败: {e}")
            
            # 创建记忆
            memory = Memory(
                id=memory_id,
                type=memory_type,
                content=content,
                metadata=metadata or {},
                embedding=embedding,
                importance=importance
            )
            
            # 存储记忆
            if memory_type == MemoryType.SHORT_TERM:
                await self._add_short_term(memory)
            elif memory_type == MemoryType.LONG_TERM:
                await self._add_long_term(memory)
                # 同步到 Markdown（新增）
                await self._markdown_memory.update_long_term(content, metadata.get("section"))
            elif memory_type == MemoryType.EPISODIC:
                await self._add_episodic(memory)
                # 同步到每日日志（新增）
                await self._markdown_memory.append_daily(content)
            
            # 更新 BM25 索引
            self._bm25_index.add_document(memory_id, content)
            
            logger.debug(f"添加记忆: {memory_id} ({memory_type.value})")
            
            return memory
    
    async def _add_short_term(self, memory: Memory) -> None:
        """添加短期记忆"""
        self._short_term[memory.id] = memory
        
        # 检查容量限制
        if len(self._short_term) > self._short_term_limit:
            # 移除最旧的记忆
            oldest_id = min(self._short_term.keys(), 
                          key=lambda k: self._short_term[k].timestamp)
            del self._short_term[oldest_id]
            logger.debug(f"移除最旧短期记忆: {oldest_id}")
    
    async def _add_long_term(self, memory: Memory) -> None:
        """添加长期记忆"""
        if self.vector_db and memory.embedding:
            try:
                # 存储到向量数据库
                await asyncio.to_thread(
                    self.vector_db.add,
                    ids=[memory.id],
                    embeddings=[memory.embedding],
                    metadatas=[{
                        "content": memory.content,
                        "timestamp": memory.timestamp.isoformat(),
                        "importance": memory.importance,
                        **memory.metadata
                    }]
                )
            except Exception as e:
                logger.error(f"存储长期记忆失败: {e}")
    
    async def _add_episodic(self, memory: Memory) -> None:
        """添加情景记忆"""
        self._episodes.append(memory)
        
        # 检查容量限制
        if len(self._episodes) > self._episode_limit:
            self._episodes.pop(0)
    
    async def search(
        self,
        query: str,
        memory_type: Optional[MemoryType] = None,
        top_k: int = 5,
        use_hybrid: bool = True
    ) -> List[SearchResult]:
        """
        搜索记忆
        
        Args:
            query: 查询文本
            memory_type: 记忆类型（None 表示搜索所有）
            top_k: 返回结果数
            use_hybrid: 是否使用混合搜索
            
        Returns:
            搜索结果列表
        """
        if use_hybrid and self.embedding_model:
            return await self._hybrid_search(query, memory_type, top_k)
        else:
            return await self._bm25_search(query, memory_type, top_k)
    
    async def _hybrid_search(
        self,
        query: str,
        memory_type: Optional[MemoryType],
        top_k: int
    ) -> List[SearchResult]:
        """混合搜索（向量 + BM25）"""
        # 向量搜索
        vector_results = await self._vector_search(query, memory_type, top_k * 2)
        
        # BM25 搜索
        bm25_results = await self._bm25_search(query, memory_type, top_k * 2)
        
        # 合并结果
        combined_scores: Dict[str, float] = {}
        
        # 向量搜索分数
        for result in vector_results:
            combined_scores[result.memory.id] = result.score * self.hybrid_weights["vector"]
        
        # BM25 分数
        for result in bm25_results:
            memory_id = result.memory.id
            if memory_id in combined_scores:
                combined_scores[memory_id] += result.score * self.hybrid_weights["bm25"]
            else:
                combined_scores[memory_id] = result.score * self.hybrid_weights["bm25"]
        
        # 排序并返回
        sorted_ids = sorted(combined_scores.keys(), 
                          key=lambda k: combined_scores[k], 
                          reverse=True)[:top_k]
        
        # 构建结果
        results = []
        memory_map = {r.memory.id: r.memory for r in vector_results + bm25_results}
        
        for rank, memory_id in enumerate(sorted_ids, 1):
            if memory_id in memory_map:
                results.append(SearchResult(
                    memory=memory_map[memory_id],
                    score=combined_scores[memory_id],
                    rank=rank
                ))
        
        return results
    
    async def _vector_search(
        self,
        query: str,
        memory_type: Optional[MemoryType],
        top_k: int
    ) -> List[SearchResult]:
        """向量搜索"""
        if not self.vector_db or not self.embedding_model:
            return []
        
        try:
            # 生成查询嵌入
            query_embedding = await self._generate_embedding(query)
            
            # 搜索向量数据库
            results = await asyncio.to_thread(
                self.vector_db.query,
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            # 构建搜索结果
            search_results = []
            if results and results.get("ids"):
                for rank, (memory_id, distance, metadata) in enumerate(
                    zip(results["ids"][0], results["distances"][0], results["metadatas"][0]),
                    1
                ):
                    # 转换距离为相似度分数
                    score = 1.0 / (1.0 + distance)
                    
                    if score >= self.similarity_threshold:
                        memory = Memory(
                            id=memory_id,
                            type=MemoryType.LONG_TERM,
                            content=metadata.get("content", ""),
                            metadata=metadata,
                            timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                            importance=metadata.get("importance", 0.5)
                        )
                        
                        search_results.append(SearchResult(
                            memory=memory,
                            score=score,
                            rank=rank
                        ))
            
            return search_results
            
        except Exception as e:
            logger.error(f"向量搜索失败: {e}")
            return []
    
    async def _bm25_search(
        self,
        query: str,
        memory_type: Optional[MemoryType],
        top_k: int
    ) -> List[SearchResult]:
        """BM25 搜索"""
        # 搜索 BM25 索引
        bm25_results = self._bm25_index.search(query, top_k * 2)
        
        # 获取记忆对象
        search_results = []
        for rank, (memory_id, score) in enumerate(bm25_results, 1):
            memory = await self._get_memory_by_id(memory_id)
            if memory:
                # 过滤记忆类型
                if memory_type is None or memory.type == memory_type:
                    search_results.append(SearchResult(
                        memory=memory,
                        score=score,
                        rank=rank
                    ))
        
        return search_results[:top_k]
    
    async def _get_memory_by_id(self, memory_id: str) -> Optional[Memory]:
        """根据 ID 获取记忆"""
        # 短期记忆
        if memory_id in self._short_term:
            memory = self._short_term[memory_id]
            memory.access_count += 1
            memory.last_access = datetime.now()
            return memory
        
        # 情景记忆
        for memory in self._episodes:
            if memory.id == memory_id:
                memory.access_count += 1
                memory.last_access = datetime.now()
                return memory
        
        # 长期记忆（从向量数据库）
        # 这里简化处理，实际需要从数据库查询
        return None
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        if not self.embedding_model:
            raise RuntimeError("嵌入模型未配置")
        
        # 这里需要根据实际的嵌入模型实现
        # 示例：假设 embedding_model 有 encode 方法
        embedding = await asyncio.to_thread(
            self.embedding_model.encode,
            text
        )
        return embedding.tolist() if hasattr(embedding, 'tolist') else embedding
    
    async def get_recent_memories(
        self,
        memory_type: MemoryType,
        limit: int = 10,
        time_window: Optional[timedelta] = None
    ) -> List[Memory]:
        """
        获取最近的记忆
        
        Args:
            memory_type: 记忆类型
            limit: 返回数量
            time_window: 时间窗口
            
        Returns:
            记忆列表
        """
        memories = []
        
        if memory_type == MemoryType.SHORT_TERM:
            memories = list(self._short_term.values())
        elif memory_type == MemoryType.EPISODIC:
            memories = self._episodes
        
        # 时间过滤
        if time_window:
            cutoff_time = datetime.now() - time_window
            memories = [m for m in memories if m.timestamp >= cutoff_time]
        
        # 按时间排序
        memories.sort(key=lambda m: m.timestamp, reverse=True)
        
        return memories[:limit]
    
    async def consolidate_memories(self) -> int:
        """
        整合记忆（将重要的短期记忆转为长期记忆）
        
        Returns:
            整合的记忆数量
        """
        consolidated = 0
        
        async with self._lock:
            # 找出重要的短期记忆
            important_memories = [
                m for m in self._short_term.values()
                if m.importance >= 0.7 or m.access_count >= 3
            ]
            
            # 转为长期记忆
            for memory in important_memories:
                try:
                    await self._add_long_term(memory)
                    consolidated += 1
                    logger.debug(f"整合记忆到长期: {memory.id}")
                except Exception as e:
                    logger.error(f"整合记忆失败: {e}")
        
        return consolidated
    
    async def clear_short_term(self) -> None:
        """清除短期记忆"""
        async with self._lock:
            self._short_term.clear()
            logger.info("清除短期记忆")
    
    async def clear_all(self) -> None:
        """清除所有记忆"""
        async with self._lock:
            self._short_term.clear()
            self._episodes.clear()
            self._bm25_index = BM25Index()
            logger.info("清除所有记忆")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取记忆统计信息
        
        Returns:
            统计信息
        """
        return {
            "short_term_count": len(self._short_term),
            "episodic_count": len(self._episodes),
            "bm25_doc_count": len(self._bm25_index._documents),
            "agent_id": self.agent_id
        }
    
    async def load_markdown_context(self, days: int = 2) -> str:
        """
        加载 Markdown 记忆上下文（新增）
        
        Args:
            days: 加载最近几天的日志
            
        Returns:
            Markdown 记忆内容
        """
        return await self._markdown_memory.load_recent(days)
    
    async def search_markdown(self, query: str, days: int = 7) -> List[str]:
        """
        搜索 Markdown 记忆（新增）
        
        Args:
            query: 搜索查询
            days: 搜索最近几天
            
        Returns:
            匹配的记忆片段
        """
        return await self._markdown_memory.search(query, days)
    
    def __repr__(self) -> str:
        return f"MemorySystem(agent={self.agent_id}, short_term={len(self._short_term)}, episodic={len(self._episodes)})"
