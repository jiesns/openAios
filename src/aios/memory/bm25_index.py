"""
AIOS v2 BM25 索引

实现 BM25 算法用于文本检索。
"""

import math
import logging
from typing import Dict, List, Tuple, Set
from collections import Counter
import re


logger = logging.getLogger(__name__)


class BM25Index:
    """
    BM25 索引
    
    实现 BM25 算法进行文本检索和排序。
    """
    
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        """
        初始化 BM25 索引
        
        Args:
            k1: 词频饱和参数（通常 1.2-2.0）
            b: 长度归一化参数（通常 0.75）
        """
        self.k1 = k1
        self.b = b
        
        # 文档存储
        self._documents: Dict[str, str] = {}  # doc_id -> content
        self._doc_lengths: Dict[str, int] = {}  # doc_id -> length
        self._avg_doc_length: float = 0.0
        
        # 倒排索引
        self._inverted_index: Dict[str, Set[str]] = {}  # term -> set(doc_ids)
        self._term_freqs: Dict[str, Dict[str, int]] = {}  # doc_id -> {term: freq}
        
        # IDF 缓存
        self._idf_cache: Dict[str, float] = {}
    
    def add_document(self, doc_id: str, content: str) -> None:
        """
        添加文档到索引
        
        Args:
            doc_id: 文档 ID
            content: 文档内容
        """
        if doc_id in self._documents:
            # 如果文档已存在，先移除
            self.remove_document(doc_id)
        
        # 分词
        terms = self._tokenize(content)
        
        # 存储文档
        self._documents[doc_id] = content
        self._doc_lengths[doc_id] = len(terms)
        
        # 更新平均文档长度
        self._update_avg_doc_length()
        
        # 构建倒排索引
        term_freq = Counter(terms)
        self._term_freqs[doc_id] = dict(term_freq)
        
        for term in term_freq.keys():
            if term not in self._inverted_index:
                self._inverted_index[term] = set()
            self._inverted_index[term].add(doc_id)
        
        # 清除 IDF 缓存
        self._idf_cache.clear()
        
        logger.debug(f"添加文档到 BM25 索引: {doc_id}")
    
    def remove_document(self, doc_id: str) -> bool:
        """
        从索引中移除文档
        
        Args:
            doc_id: 文档 ID
            
        Returns:
            是否成功
        """
        if doc_id not in self._documents:
            return False
        
        # 从倒排索引中移除
        if doc_id in self._term_freqs:
            for term in self._term_freqs[doc_id].keys():
                if term in self._inverted_index:
                    self._inverted_index[term].discard(doc_id)
                    if not self._inverted_index[term]:
                        del self._inverted_index[term]
            
            del self._term_freqs[doc_id]
        
        # 移除文档
        del self._documents[doc_id]
        del self._doc_lengths[doc_id]
        
        # 更新平均文档长度
        self._update_avg_doc_length()
        
        # 清除 IDF 缓存
        self._idf_cache.clear()
        
        logger.debug(f"从 BM25 索引移除文档: {doc_id}")
        
        return True
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        搜索文档
        
        Args:
            query: 查询文本
            top_k: 返回结果数
            
        Returns:
            (doc_id, score) 列表，按分数降序排列
        """
        if not self._documents:
            return []
        
        # 分词
        query_terms = self._tokenize(query)
        if not query_terms:
            return []
        
        # 计算每个文档的 BM25 分数
        scores: Dict[str, float] = {}
        
        for term in query_terms:
            if term not in self._inverted_index:
                continue
            
            # 计算 IDF
            idf = self._get_idf(term)
            
            # 遍历包含该词的文档
            for doc_id in self._inverted_index[term]:
                if doc_id not in scores:
                    scores[doc_id] = 0.0
                
                # 计算 BM25 分数
                tf = self._term_freqs[doc_id].get(term, 0)
                doc_length = self._doc_lengths[doc_id]
                
                # BM25 公式
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (
                    1 - self.b + self.b * (doc_length / self._avg_doc_length)
                )
                
                scores[doc_id] += idf * (numerator / denominator)
        
        # 排序并返回 top_k
        sorted_results = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_k]
        
        return sorted_results
    
    def _tokenize(self, text: str) -> List[str]:
        """
        分词
        
        Args:
            text: 文本
            
        Returns:
            词列表
        """
        # 转小写
        text = text.lower()
        
        # 简单分词：按空格和标点分割
        # 支持中英文
        tokens = re.findall(r'\w+', text)
        
        # 过滤停用词（简化版）
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
                    '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
                    '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有'}
        
        tokens = [t for t in tokens if t not in stopwords and len(t) > 1]
        
        return tokens
    
    def _get_idf(self, term: str) -> float:
        """
        计算 IDF（逆文档频率）
        
        Args:
            term: 词项
            
        Returns:
            IDF 值
        """
        if term in self._idf_cache:
            return self._idf_cache[term]
        
        # 包含该词的文档数
        df = len(self._inverted_index.get(term, set()))
        
        if df == 0:
            return 0.0
        
        # 总文档数
        N = len(self._documents)
        
        # IDF 公式：log((N - df + 0.5) / (df + 0.5) + 1)
        idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
        
        # 缓存
        self._idf_cache[term] = idf
        
        return idf
    
    def _update_avg_doc_length(self) -> None:
        """更新平均文档长度"""
        if self._doc_lengths:
            self._avg_doc_length = sum(self._doc_lengths.values()) / len(self._doc_lengths)
        else:
            self._avg_doc_length = 0.0
    
    def get_document(self, doc_id: str) -> str:
        """
        获取文档内容
        
        Args:
            doc_id: 文档 ID
            
        Returns:
            文档内容
        """
        return self._documents.get(doc_id, "")
    
    def get_stats(self) -> Dict[str, any]:
        """
        获取索引统计信息
        
        Returns:
            统计信息
        """
        return {
            "doc_count": len(self._documents),
            "term_count": len(self._inverted_index),
            "avg_doc_length": self._avg_doc_length,
            "k1": self.k1,
            "b": self.b
        }
    
    def clear(self) -> None:
        """清除索引"""
        self._documents.clear()
        self._doc_lengths.clear()
        self._inverted_index.clear()
        self._term_freqs.clear()
        self._idf_cache.clear()
        self._avg_doc_length = 0.0
        logger.info("清除 BM25 索引")
    
    def __len__(self) -> int:
        return len(self._documents)
    
    def __repr__(self) -> str:
        return f"BM25Index(docs={len(self._documents)}, terms={len(self._inverted_index)})"
