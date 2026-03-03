"""
会话压缩与记忆刷新系统

自动监控会话 token 使用量，在接近上下文限制时触发压缩和记忆刷新。
"""

import logging
from typing import Optional, Callable, List, Dict, Any
from datetime import datetime
import tiktoken

logger = logging.getLogger(__name__)


class SessionCompaction:
    """会话压缩管理器"""
    
    def __init__(
        self,
        threshold: int = 100000,
        reserve: int = 20000,
        model: str = "gpt-4",
        memory_callback: Optional[Callable] = None,
        compaction_callback: Optional[Callable] = None
    ):
        """
        初始化会话压缩管理器
        
        Args:
            threshold: token 阈值，超过此值触发压缩
            reserve: 保留的 token 数量
            model: 模型名称，用于 token 计数
            memory_callback: 记忆刷新回调函数
            compaction_callback: 压缩回调函数
        """
        self.threshold = threshold
        self.reserve = reserve
        self.model = model
        self.memory_callback = memory_callback
        self.compaction_callback = compaction_callback
        
        # 初始化 tokenizer
        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            logger.warning(f"模型 {model} 不支持，使用 cl100k_base 编码")
            self.encoding = tiktoken.get_encoding("cl100k_base")
        
        # 统计信息
        self.stats = {
            'total_compactions': 0,
            'total_tokens_saved': 0,
            'last_compaction': None
        }
    
    def count_tokens(self, text: str) -> int:
        """
        计算文本的 token 数量
        
        Args:
            text: 文本内容
            
        Returns:
            token 数量
        """
        try:
            return len(self.encoding.encode(text))
        except Exception as e:
            logger.error(f"计算 token 失败: {e}")
            # 粗略估计：1 token ≈ 4 字符
            return len(text) // 4
    
    def count_messages_tokens(self, messages: List[Dict[str, Any]]) -> int:
        """
        计算消息列表的 token 数量
        
        Args:
            messages: 消息列表
            
        Returns:
            总 token 数量
        """
        total = 0
        for message in messages:
            # 计算角色和内容的 token
            total += self.count_tokens(message.get('role', ''))
            total += self.count_tokens(message.get('content', ''))
            # 每条消息的格式开销约 4 tokens
            total += 4
        
        return total

    def should_compact(self, current_tokens: int) -> bool:
        """
        检查是否应该触发压缩
        
        Args:
            current_tokens: 当前 token 数量
            
        Returns:
            是否应该压缩
        """
        return current_tokens >= self.threshold
    
    async def flush_memory(self, messages: List[Dict[str, Any]]) -> dict:
        """
        刷新记忆：将重要信息保存到长期记忆
        
        Args:
            messages: 消息列表
            
        Returns:
            刷新结果
        """
        result = {
            'success': False,
            'messages_processed': 0,
            'memory_items': 0,
            'error': None
        }
        
        try:
            if self.memory_callback:
                # 调用记忆回调
                memory_items = await self.memory_callback(messages)
                result['memory_items'] = len(memory_items) if memory_items else 0
                result['success'] = True
            else:
                logger.warning("未设置记忆回调函数")
            
            result['messages_processed'] = len(messages)
            
        except Exception as e:
            logger.error(f"刷新记忆失败: {e}")
            result['error'] = str(e)
        
        return result
    
    async def compact_session(
        self,
        messages: List[Dict[str, Any]],
        current_tokens: int
    ) -> dict:
        """
        压缩会话：保留重要消息，删除或总结其他消息
        
        Args:
            messages: 消息列表
            current_tokens: 当前 token 数量
            
        Returns:
            压缩结果
        """
        result = {
            'success': False,
            'original_count': len(messages),
            'original_tokens': current_tokens,
            'compacted_count': 0,
            'compacted_tokens': 0,
            'tokens_saved': 0,
            'strategy': None,
            'error': None
        }
        
        try:
            # 计算需要删除的 token 数量
            target_tokens = self.threshold - self.reserve
            tokens_to_remove = current_tokens - target_tokens
            
            logger.info(f"开始压缩会话: 当前 {current_tokens} tokens, 目标 {target_tokens} tokens")
            
            # 策略 1: 使用自定义压缩回调
            if self.compaction_callback:
                compacted_messages = await self.compaction_callback(
                    messages,
                    tokens_to_remove
                )
                result['strategy'] = 'custom'
            else:
                # 策略 2: 默认压缩策略
                compacted_messages = self._default_compaction(
                    messages,
                    tokens_to_remove
                )
                result['strategy'] = 'default'
            
            # 计算压缩后的 token 数量
            compacted_tokens = self.count_messages_tokens(compacted_messages)
            
            result['success'] = True
            result['compacted_count'] = len(compacted_messages)
            result['compacted_tokens'] = compacted_tokens
            result['tokens_saved'] = current_tokens - compacted_tokens
            
            # 更新统计
            self.stats['total_compactions'] += 1
            self.stats['total_tokens_saved'] += result['tokens_saved']
            self.stats['last_compaction'] = datetime.now().isoformat()
            
            logger.info(
                f"压缩完成: {result['original_count']} -> {result['compacted_count']} 消息, "
                f"{result['original_tokens']} -> {result['compacted_tokens']} tokens, "
                f"节省 {result['tokens_saved']} tokens"
            )
            
        except Exception as e:
            logger.error(f"压缩会话失败: {e}")
            result['error'] = str(e)
        
        return result
    
    def _default_compaction(
        self,
        messages: List[Dict[str, Any]],
        tokens_to_remove: int
    ) -> List[Dict[str, Any]]:
        """
        默认压缩策略：保留系统消息和最近的消息
        
        Args:
            messages: 消息列表
            tokens_to_remove: 需要删除的 token 数量
            
        Returns:
            压缩后的消息列表
        """
        if not messages:
            return []
        
        # 1. 保留系统消息
        system_messages = [m for m in messages if m.get('role') == 'system']
        other_messages = [m for m in messages if m.get('role') != 'system']
        
        # 2. 从旧消息开始删除，直到达到目标
        removed_tokens = 0
        keep_index = 0
        
        for i, message in enumerate(other_messages):
            if removed_tokens >= tokens_to_remove:
                keep_index = i
                break
            
            message_tokens = self.count_tokens(message.get('content', ''))
            removed_tokens += message_tokens
        
        # 3. 保留系统消息 + 最近的消息
        kept_messages = system_messages + other_messages[keep_index:]
        
        # 4. 如果删除了消息，添加一个总结消息
        if keep_index > 0:
            summary_message = {
                'role': 'system',
                'content': f'[会话压缩] 已删除 {keep_index} 条早期消息以节省空间。'
            }
            kept_messages.insert(len(system_messages), summary_message)
        
        return kept_messages
    
    async def check_and_compact(
        self,
        messages: List[Dict[str, Any]]
    ) -> dict:
        """
        检查并在需要时压缩会话
        
        Args:
            messages: 消息列表
            
        Returns:
            操作结果
        """
        result = {
            'checked': True,
            'current_tokens': 0,
            'should_compact': False,
            'memory_flushed': False,
            'compacted': False,
            'memory_result': None,
            'compaction_result': None
        }
        
        # 计算当前 token 数量
        current_tokens = self.count_messages_tokens(messages)
        result['current_tokens'] = current_tokens
        
        # 检查是否需要压缩
        if not self.should_compact(current_tokens):
            logger.debug(f"当前 {current_tokens} tokens, 未达到阈值 {self.threshold}")
            return result
        
        result['should_compact'] = True
        logger.info(f"触发压缩: 当前 {current_tokens} tokens, 阈值 {self.threshold}")
        
        # 1. 刷新记忆
        memory_result = await self.flush_memory(messages)
        result['memory_result'] = memory_result
        result['memory_flushed'] = memory_result['success']
        
        # 2. 压缩会话
        compaction_result = await self.compact_session(messages, current_tokens)
        result['compaction_result'] = compaction_result
        result['compacted'] = compaction_result['success']
        
        return result
    
    def get_stats(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        return {
            'threshold': self.threshold,
            'reserve': self.reserve,
            'model': self.model,
            'total_compactions': self.stats['total_compactions'],
            'total_tokens_saved': self.stats['total_tokens_saved'],
            'last_compaction': self.stats['last_compaction']
        }
    
    def reset_stats(self):
        """重置统计信息"""
        self.stats = {
            'total_compactions': 0,
            'total_tokens_saved': 0,
            'last_compaction': None
        }
        logger.info("统计信息已重置")


class TokenCounter:
    """Token 计数器，用于跟踪会话的 token 使用"""
    
    def __init__(self, model: str = "gpt-4"):
        """
        初始化 token 计数器
        
        Args:
            model: 模型名称
        """
        self.model = model
        
        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            logger.warning(f"模型 {model} 不支持，使用 cl100k_base 编码")
            self.encoding = tiktoken.get_encoding("cl100k_base")
        
        self.total_tokens = 0
        self.message_tokens: List[int] = []
    
    def count(self, text: str) -> int:
        """计算文本的 token 数量"""
        try:
            return len(self.encoding.encode(text))
        except Exception as e:
            logger.error(f"计算 token 失败: {e}")
            return len(text) // 4
    
    def add_message(self, message: Dict[str, Any]) -> int:
        """
        添加消息并计算 token
        
        Args:
            message: 消息
            
        Returns:
            消息的 token 数量
        """
        tokens = self.count(message.get('role', ''))
        tokens += self.count(message.get('content', ''))
        tokens += 4  # 格式开销
        
        self.message_tokens.append(tokens)
        self.total_tokens += tokens
        
        return tokens
    
    def get_total(self) -> int:
        """获取总 token 数量"""
        return self.total_tokens
    
    def get_message_tokens(self) -> List[int]:
        """获取每条消息的 token 数量"""
        return self.message_tokens.copy()
    
    def reset(self):
        """重置计数器"""
        self.total_tokens = 0
        self.message_tokens = []
