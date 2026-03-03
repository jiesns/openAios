"""配对码生成器"""

import secrets
from typing import Set


class PairingCodeGenerator:
    """配对码生成器
    
    生成 6 位配对码，使用大写字母和数字，排除易混淆字符（0、O、I、1）。
    """
    
    # 排除易混淆字符：0、O、I、1
    CHARSET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    CODE_LENGTH = 6
    
    @staticmethod
    def generate() -> str:
        """生成配对码
        
        Returns:
            6 位配对码
        """
        return ''.join(
            secrets.choice(PairingCodeGenerator.CHARSET)
            for _ in range(PairingCodeGenerator.CODE_LENGTH)
        )
    
    @staticmethod
    def is_unique(code: str, existing_codes: Set[str]) -> bool:
        """检查配对码是否唯一
        
        Args:
            code: 配对码
            existing_codes: 现有配对码集合
            
        Returns:
            是否唯一
        """
        return code not in existing_codes
    
    @staticmethod
    def generate_unique(existing_codes: Set[str], max_retries: int = 3) -> str:
        """生成唯一的配对码
        
        Args:
            existing_codes: 现有配对码集合
            max_retries: 最大重试次数
            
        Returns:
            唯一的配对码
            
        Raises:
            RuntimeError: 如果重试次数用尽仍无法生成唯一码
        """
        for attempt in range(max_retries):
            code = PairingCodeGenerator.generate()
            if PairingCodeGenerator.is_unique(code, existing_codes):
                return code
        
        raise RuntimeError(
            f"Failed to generate unique pairing code after {max_retries} attempts"
        )
