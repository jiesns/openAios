"""浏览器安全管理"""

import logging
import re
from typing import List, Optional
from urllib.parse import urlparse

from aios.browser.exceptions import SecurityError

logger = logging.getLogger(__name__)


class SecurityManager:
    """浏览器安全管理器
    
    提供 URL 白名单检查和访问审计功能。
    """
    
    def __init__(
        self,
        url_whitelist: Optional[List[str]] = None,
        enable_whitelist: bool = False
    ):
        """初始化安全管理器
        
        Args:
            url_whitelist: URL 白名单列表
            enable_whitelist: 是否启用白名单检查
        """
        self.url_whitelist = url_whitelist or []
        self.enable_whitelist = enable_whitelist
        
        # 编译白名单模式
        self._whitelist_patterns = []
        for pattern in self.url_whitelist:
            self._whitelist_patterns.append(self._compile_pattern(pattern))
    
    def _compile_pattern(self, pattern: str) -> re.Pattern:
        """编译白名单模式
        
        支持：
        - 完整 URL: https://example.com
        - 域名: example.com
        - 通配符: *.example.com
        
        Args:
            pattern: 模式字符串
            
        Returns:
            编译后的正则表达式
        """
        # 如果是完整 URL，直接转义
        if pattern.startswith("http://") or pattern.startswith("https://"):
            pattern = re.escape(pattern)
            pattern = pattern.replace(r"\*", ".*")
            return re.compile(f"^{pattern}$", re.IGNORECASE)
        
        # 否则作为域名模式处理
        # 转义特殊字符
        pattern = re.escape(pattern)
        
        # 替换通配符
        pattern = pattern.replace(r"\*", ".*")
        
        # 域名模式可以匹配任何协议
        # 例如: example.com 可以匹配 https://example.com 或 http://example.com
        return re.compile(f"^{pattern}$", re.IGNORECASE)
    
    def check_url(self, url: str) -> bool:
        """检查 URL 是否允许访问
        
        Args:
            url: 目标 URL
            
        Returns:
            是否允许访问
            
        Raises:
            SecurityError: URL 不在白名单中
        """
        # 如果未启用白名单，允许所有 URL
        if not self.enable_whitelist:
            return True
        
        # 解析 URL
        parsed = urlparse(url)
        
        # 检查协议
        if parsed.scheme not in ["http", "https"]:
            raise SecurityError(f"不支持的协议: {parsed.scheme}")
        
        # 检查白名单
        for i, pattern in enumerate(self._whitelist_patterns):
            original_pattern = self.url_whitelist[i]
            
            # 检查完整 URL
            if pattern.match(url):
                logger.debug(f"URL 匹配白名单: {url} (模式: {original_pattern})")
                return True
            
            # 检查域名
            if parsed.netloc:
                # 对于通配符模式，需要特殊处理
                if original_pattern.startswith("*."):
                    # *.example.com 应该匹配 example.com 和 sub.example.com
                    base_domain = original_pattern[2:]  # 移除 *.
                    if parsed.netloc == base_domain or parsed.netloc.endswith("." + base_domain):
                        logger.debug(f"域名匹配白名单: {parsed.netloc} (模式: {original_pattern})")
                        return True
                elif pattern.match(parsed.netloc):
                    logger.debug(f"域名匹配白名单: {parsed.netloc} (模式: {original_pattern})")
                    return True
        
        # 不在白名单中
        raise SecurityError(
            f"URL 不在白名单中: {url}\n"
            f"允许的模式: {self.url_whitelist}"
        )
    
    def log_access(
        self,
        url: str,
        operation: str,
        result: str,
        session_id: Optional[str] = None,
        error: Optional[str] = None
    ) -> None:
        """记录访问日志
        
        Args:
            url: 访问的 URL
            operation: 操作类型
            result: 操作结果 (success/error)
            session_id: 会话 ID
            error: 错误信息（如果有）
        """
        log_data = {
            "url": url,
            "operation": operation,
            "result": result,
            "session_id": session_id,
        }
        
        if error:
            log_data["error"] = error
        
        if result == "success":
            logger.info(f"浏览器操作成功", extra=log_data)
        else:
            logger.warning(f"浏览器操作失败", extra=log_data)
    
    def add_to_whitelist(self, pattern: str) -> None:
        """添加模式到白名单
        
        Args:
            pattern: URL 模式
        """
        if pattern not in self.url_whitelist:
            self.url_whitelist.append(pattern)
            self._whitelist_patterns.append(self._compile_pattern(pattern))
            logger.info(f"已添加到白名单: {pattern}")
    
    def remove_from_whitelist(self, pattern: str) -> bool:
        """从白名单移除模式
        
        Args:
            pattern: URL 模式
            
        Returns:
            是否成功移除
        """
        if pattern in self.url_whitelist:
            index = self.url_whitelist.index(pattern)
            self.url_whitelist.pop(index)
            self._whitelist_patterns.pop(index)
            logger.info(f"已从白名单移除: {pattern}")
            return True
        return False
    
    def get_whitelist(self) -> List[str]:
        """获取白名单列表
        
        Returns:
            白名单模式列表
        """
        return self.url_whitelist.copy()
    
    def __repr__(self) -> str:
        """字符串表示"""
        return (
            f"SecurityManager("
            f"enabled={self.enable_whitelist}, "
            f"patterns={len(self.url_whitelist)})"
        )
