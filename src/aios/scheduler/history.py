"""
任务执行历史管理

负责记录和查询任务执行历史。
"""

import json
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from .models import TaskExecutionResult

logger = logging.getLogger(__name__)


class TaskHistory:
    """任务执行历史管理器"""
    
    def __init__(
        self,
        history_file: Path,
        max_file_size: int = 10 * 1024 * 1024  # 10MB
    ):
        """
        初始化历史管理器
        
        Args:
            history_file: 历史文件路径
            max_file_size: 最大文件大小（字节）
        """
        self.history_file = history_file
        self.max_file_size = max_file_size
        
        # 确保目录存在
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
    
    def add_result(self, result: TaskExecutionResult) -> None:
        """
        添加执行结果
        
        Args:
            result: 执行结果
        """
        try:
            # 检查文件大小，如果超过限制则轮转
            if self.history_file.exists():
                file_size = self.history_file.stat().st_size
                if file_size >= self.max_file_size:
                    self._rotate_file()
            
            # 追加记录到文件
            with open(self.history_file, 'a', encoding='utf-8') as f:
                json.dump(result.to_dict(), f, ensure_ascii=False)
                f.write('\n')
            
            logger.debug(f"记录任务执行历史: {result.task_id}")
            
        except Exception as e:
            logger.error(f"记录执行历史失败: {e}", exc_info=True)
    
    def get_history(
        self,
        task_id: Optional[str] = None,
        limit: int = 100
    ) -> List[TaskExecutionResult]:
        """
        获取执行历史
        
        Args:
            task_id: 任务 ID，如果为 None 则返回所有任务的历史
            limit: 返回记录数限制
            
        Returns:
            执行结果列表
        """
        if not self.history_file.exists():
            return []
        
        results = []
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        data = json.loads(line)
                        result = TaskExecutionResult.from_dict(data)
                        
                        # 过滤任务 ID
                        if task_id is None or result.task_id == task_id:
                            results.append(result)
                            
                            # 达到限制则停止
                            if len(results) >= limit:
                                break
                    
                    except Exception as e:
                        logger.warning(f"解析历史记录失败: {e}")
                        continue
            
            # 返回最新的记录（倒序）
            return list(reversed(results[-limit:]))
            
        except Exception as e:
            logger.error(f"读取执行历史失败: {e}", exc_info=True)
            return []
    
    def get_latest(self, task_id: str) -> Optional[TaskExecutionResult]:
        """
        获取任务的最新执行结果
        
        Args:
            task_id: 任务 ID
            
        Returns:
            最新执行结果，如果不存在则返回 None
        """
        history = self.get_history(task_id=task_id, limit=1)
        return history[0] if history else None
    
    def _rotate_file(self) -> None:
        """轮转历史文件"""
        try:
            # 生成备份文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = self.history_file.with_suffix(f'.{timestamp}.jsonl')
            
            # 重命名当前文件
            self.history_file.rename(backup_file)
            
            logger.info(f"历史文件已轮转: {backup_file}")
            
        except Exception as e:
            logger.error(f"轮转历史文件失败: {e}", exc_info=True)
    
    def clear(self) -> None:
        """清空历史记录"""
        try:
            if self.history_file.exists():
                self.history_file.unlink()
                logger.info("历史记录已清空")
        except Exception as e:
            logger.error(f"清空历史记录失败: {e}", exc_info=True)
    
    def get_stats(self, task_id: Optional[str] = None) -> dict:
        """
        获取执行统计
        
        Args:
            task_id: 任务 ID，如果为 None 则统计所有任务
            
        Returns:
            统计信息字典
        """
        history = self.get_history(task_id=task_id, limit=1000)
        
        if not history:
            return {
                'total': 0,
                'success': 0,
                'failure': 0,
                'timeout': 0,
                'success_rate': 0.0,
                'avg_duration': 0.0
            }
        
        total = len(history)
        success = sum(1 for r in history if r.status.value == 'success')
        failure = sum(1 for r in history if r.status.value == 'failure')
        timeout = sum(1 for r in history if r.status.value == 'timeout')
        
        success_rate = success / total if total > 0 else 0.0
        avg_duration = sum(r.duration for r in history) / total if total > 0 else 0.0
        
        return {
            'total': total,
            'success': success,
            'failure': failure,
            'timeout': timeout,
            'success_rate': success_rate,
            'avg_duration': avg_duration
        }
