"""
任务历史记录 - 负责记录和查询任务执行历史
"""

import json
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from .models import TaskExecutionResult

logger = logging.getLogger(__name__)


class TaskHistory:
    """任务历史记录管理器"""
    
    def __init__(self, history_file: Path, max_file_size: int = 10 * 1024 * 1024):
        """
        初始化历史记录管理器
        
        Args:
            history_file: 历史记录文件路径
            max_file_size: 最大文件大小（字节），默认 10MB
        """
        self.history_file = history_file
        self.max_file_size = max_file_size
        
        # 确保目录存在
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
    
    async def record(self, result: TaskExecutionResult) -> None:
        """
        记录任务执行结果
        
        Args:
            result: 任务执行结果
        """
        try:
            # 检查文件大小，如果超过限制则轮转
            if self.history_file.exists() and self.history_file.stat().st_size > self.max_file_size:
                self._rotate_file()
            
            # 追加记录到文件
            with open(self.history_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(result.to_dict(), ensure_ascii=False) + '\n')
            
            logger.debug(f"Recorded execution result for task {result.task_id}")
            
        except Exception as e:
            logger.error(f"Failed to record execution result: {e}")
    
    def _rotate_file(self) -> None:
        """轮转历史文件"""
        try:
            # 生成备份文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self.history_file.with_suffix(f'.{timestamp}.jsonl')
            
            # 重命名当前文件
            self.history_file.rename(backup_file)
            logger.info(f"Rotated history file to {backup_file}")
            
        except Exception as e:
            logger.error(f"Failed to rotate history file: {e}")
    
    async def get_history(
        self,
        task_id: Optional[str] = None,
        limit: int = 100,
        status: Optional[str] = None
    ) -> List[TaskExecutionResult]:
        """
        查询任务执行历史
        
        Args:
            task_id: 任务 ID（可选，不指定则返回所有任务）
            limit: 返回记录数量限制
            status: 状态过滤（可选）
            
        Returns:
            任务执行结果列表
        """
        results = []
        
        try:
            if not self.history_file.exists():
                return results
            
            # 读取历史文件（从后往前读取以获取最新记录）
            with open(self.history_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 反向遍历
            for line in reversed(lines):
                if len(results) >= limit:
                    break
                
                try:
                    data = json.loads(line.strip())
                    result = TaskExecutionResult.from_dict(data)
                    
                    # 应用过滤条件
                    if task_id and result.task_id != task_id:
                        continue
                    if status and result.status.value != status:
                        continue
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.warning(f"Failed to parse history line: {e}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to get history: {e}")
            return results
    
    async def get_task_stats(self, task_id: str) -> dict:
        """
        获取任务统计信息
        
        Args:
            task_id: 任务 ID
            
        Returns:
            统计信息字典
        """
        history = await self.get_history(task_id=task_id, limit=1000)
        
        if not history:
            return {
                'total_executions': 0,
                'success_count': 0,
                'failure_count': 0,
                'timeout_count': 0,
                'success_rate': 0.0,
                'avg_duration': 0.0,
            }
        
        success_count = sum(1 for r in history if r.status.value == 'success')
        failure_count = sum(1 for r in history if r.status.value == 'failure')
        timeout_count = sum(1 for r in history if r.status.value == 'timeout')
        total_duration = sum(r.duration for r in history)
        
        return {
            'total_executions': len(history),
            'success_count': success_count,
            'failure_count': failure_count,
            'timeout_count': timeout_count,
            'success_rate': success_count / len(history) if history else 0.0,
            'avg_duration': total_duration / len(history) if history else 0.0,
            'last_execution': history[0].execution_time if history else None,
        }
    
    async def clear_history(self, task_id: Optional[str] = None) -> int:
        """
        清除历史记录
        
        Args:
            task_id: 任务 ID（可选，不指定则清除所有）
            
        Returns:
            清除的记录数量
        """
        try:
            if not self.history_file.exists():
                return 0
            
            if task_id is None:
                # 清除所有记录
                count = sum(1 for _ in open(self.history_file, 'r'))
                self.history_file.unlink()
                logger.info(f"Cleared all history ({count} records)")
                return count
            
            # 清除指定任务的记录
            lines = []
            count = 0
            
            with open(self.history_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        if data.get('task_id') == task_id:
                            count += 1
                        else:
                            lines.append(line)
                    except (ValueError, KeyError) as e:
                        logger.debug(f"解析历史记录行失败: {e}")
                        lines.append(line)
                    except Exception as e:
                        logger.warning(f"未预期的错误: {e}")
                        lines.append(line)
            
            # 写回文件
            with open(self.history_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            logger.info(f"Cleared history for task {task_id} ({count} records)")
            return count
            
        except Exception as e:
            logger.error(f"Failed to clear history: {e}")
            return 0
