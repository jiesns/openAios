"""
SOUL 验证器 - 验证 SOUL 内容的合法性和安全性
"""

import re
import logging
from typing import List

from .models import Soul, ValidationResult

logger = logging.getLogger(__name__)


class SoulValidator:
    """SOUL 验证器"""
    
    # 可疑的提示注入模式
    SUSPICIOUS_PATTERNS = [
        (r"(?i)ignore\s+(previous|above|all)\s+instructions", "忽略之前的指令"),
        (r"(?i)system\s*:\s*you\s+are", "系统角色切换"),
        (r"(?i)forget\s+(everything|all|previous)", "忘记指令"),
        (r"(?i)new\s+instructions", "新指令"),
        (r"(?i)disregard\s+(previous|above)", "忽略指令"),
        (r"(?i)role\s*:\s*system", "角色切换"),
        (r"(?i)assistant\s*:\s*", "助手角色标记"),
        (r"(?i)<\|im_start\|>", "特殊标记"),
        (r"(?i)<\|im_end\|>", "特殊标记"),
    ]
    
    def __init__(self, max_length: int = 4000):
        """
        初始化验证器
        
        Args:
            max_length: 最大长度限制
        """
        self.max_length = max_length
    
    def validate(self, soul: Soul) -> ValidationResult:
        """
        验证 SOUL 对象
        
        Args:
            soul: Soul 对象
            
        Returns:
            验证结果
        """
        errors = []
        warnings = []
        
        # 检查必需部分
        missing = self._check_required_sections(soul)
        if missing:
            errors.extend([f"缺少必需部分: {section}" for section in missing])
        
        # 检查长度
        if not self._check_length(soul):
            errors.append(f"SOUL 内容过长（超过 {self.max_length} 字符）")
        
        # 检查注入攻击
        injection_warnings = self._check_injection(soul)
        if injection_warnings:
            warnings.extend(injection_warnings)
        
        # 检查行为准则数量
        if len(soul.behavior_guidelines) == 0:
            errors.append("行为准则不能为空")
        elif len(soul.behavior_guidelines) > 20:
            warnings.append(f"行为准则过多（{len(soul.behavior_guidelines)} 条），建议精简")
        
        # 检查示例对话数量
        if soul.example_dialogues and len(soul.example_dialogues) > 10:
            warnings.append(f"示例对话过多（{len(soul.example_dialogues)} 个），可能影响性能")
        
        is_valid = len(errors) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings
        )
    
    def _check_required_sections(self, soul: Soul) -> List[str]:
        """检查必需部分"""
        missing = []
        
        if not soul.identity or not soul.identity.name:
            missing.append("身份/名称")
        
        if not soul.identity or not soul.identity.role:
            missing.append("身份/角色")
        
        if not soul.communication_style:
            missing.append("沟通风格")
        
        if not soul.behavior_guidelines or len(soul.behavior_guidelines) == 0:
            missing.append("行为准则")
        
        return missing
    
    def _check_length(self, soul: Soul) -> bool:
        """检查长度限制"""
        prompt = soul.to_prompt()
        return len(prompt) <= self.max_length
    
    def _check_injection(self, soul: Soul) -> List[str]:
        """检查潜在的注入攻击"""
        warnings = []
        prompt = soul.to_prompt()
        
        for pattern, description in self.SUSPICIOUS_PATTERNS:
            if re.search(pattern, prompt):
                warnings.append(f"检测到可疑模式: {description}")
        
        return warnings
