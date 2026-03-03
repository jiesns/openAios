"""浏览器操作"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional, List, Literal

from aios.browser.exceptions import (
    NavigationError,
    ElementNotFoundError,
    TimeoutError,
    BrowserError
)
from aios.browser.security import SecurityManager

logger = logging.getLogger(__name__)

WaitUntil = Literal["load", "domcontentloaded", "networkidle", "commit"]


def _is_playwright_timeout(error: Exception) -> bool:
    """检查是否为 Playwright 超时错误"""
    return error.__class__.__name__ == "TimeoutError" and "playwright" in str(type(error).__module__)


class BrowserOperations:
    """浏览器操作封装
    
    提供所有浏览器操作的统一接口。
    """
    
    def __init__(
        self,
        page: Any,  # playwright.async_api.Page
        security_manager: Optional[SecurityManager] = None,
        default_timeout: int = 30000
    ):
        """初始化浏览器操作
        
        Args:
            page: Playwright 页面对象
            security_manager: 安全管理器
            default_timeout: 默认超时时间（毫秒）
        """
        self.page = page
        self.security_manager = security_manager
        self.default_timeout = default_timeout
        
        # 设置默认超时
        page.set_default_timeout(default_timeout)
    
    async def navigate(
        self,
        url: str,
        wait_until: WaitUntil = "load",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """导航到 URL
        
        Args:
            url: 目标 URL
            wait_until: 等待条件
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
            
        Raises:
            SecurityError: URL 不在白名单中
            NavigationError: 导航失败
            TimeoutError: 操作超时
        """
        # 安全检查
        if self.security_manager:
            self.security_manager.check_url(url)
        
        try:
            # 导航
            response = await self.page.goto(
                url,
                wait_until=wait_until,
                timeout=timeout or self.default_timeout
            )
            
            # 获取页面信息
            title = await self.page.title()
            final_url = self.page.url
            
            # 记录访问
            if self.security_manager:
                self.security_manager.log_access(
                    url=final_url,
                    operation="navigate",
                    result="success"
                )
            
            return {
                "status": "success",
                "operation": "navigate",
                "data": {
                    "url": final_url,
                    "title": title,
                    "status_code": response.status if response else None
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"导航超时: {url}"
                logger.error(error_msg)
                if self.security_manager:
                    self.security_manager.log_access(
                        url=url,
                        operation="navigate",
                        result="error",
                        error=error_msg
                    )
                raise TimeoutError(error_msg) from e
            else:

                error_msg = f"导航失败: {url} - {str(e)}"
                logger.error(error_msg)
                if self.security_manager:
                    self.security_manager.log_access(
                        url=url,
                        operation="navigate",
                        result="error",
                        error=error_msg
                    )
                raise NavigationError(error_msg) from e
    
    async def click(
        self,
        selector: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """点击元素
        
        Args:
            selector: 元素选择器
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
            
        Raises:
            ElementNotFoundError: 元素未找到
            TimeoutError: 操作超时
        """
        try:
            await self.page.click(
                selector,
                timeout=timeout or self.default_timeout
            )
            
            return {
                "status": "success",
                "operation": "click",
                "data": {
                    "selector": selector,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"点击超时: {selector}"
                logger.error(error_msg)
                raise TimeoutError(error_msg) from e
            else:

                error_msg = f"点击失败: {selector} - {str(e)}"
                logger.error(error_msg)
                raise ElementNotFoundError(error_msg) from e
    
    async def fill(
        self,
        selector: str,
        text: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """填写输入框
        
        Args:
            selector: 元素选择器
            text: 输入文本
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            await self.page.fill(
                selector,
                text,
                timeout=timeout or self.default_timeout
            )
            
            return {
                "status": "success",
                "operation": "fill",
                "data": {
                    "selector": selector,
                    "text_length": len(text),
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"填写超时: {selector}"
                logger.error(error_msg)
                raise TimeoutError(error_msg) from e
            else:

                error_msg = f"填写失败: {selector} - {str(e)}"
                logger.error(error_msg)
                raise ElementNotFoundError(error_msg) from e
    
    async def get_text(
        self,
        selector: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取元素文本
        
        Args:
            selector: 元素选择器
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            text = await self.page.text_content(
                selector,
                timeout=timeout or self.default_timeout
            )
            
            return {
                "status": "success",
                "operation": "get_text",
                "data": {
                    "selector": selector,
                    "text": text or "",
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"获取文本超时: {selector}"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e
            
        except Exception as e:
            error_msg = f"获取文本失败: {selector} - {str(e)}"
            logger.error(error_msg)
            raise ElementNotFoundError(error_msg) from e
    
    async def screenshot(
        self,
        path: str,
        full_page: bool = False,
        selector: Optional[str] = None,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """截图
        
        Args:
            path: 保存路径
            full_page: 是否全页面截图
            selector: 元素选择器（截取特定元素）
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            # 确保目录存在
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            
            if selector:
                # 元素截图
                element = await self.page.wait_for_selector(
                    selector,
                    timeout=timeout or self.default_timeout
                )
                await element.screenshot(path=path)
            else:

                # 页面截图
                await self.page.screenshot(
                    path=path,
                    full_page=full_page
                )
            
            return {
                "status": "success",
                "operation": "screenshot",
                "data": {
                    "path": path,
                    "full_page": full_page,
                    "selector": selector,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            error_msg = f"截图失败: {str(e)}"
            logger.error(error_msg)
            raise BrowserError(error_msg) from e
    
    async def pdf(
        self,
        path: str,
        format: str = "A4",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """生成 PDF
        
        Args:
            path: 保存路径
            format: 页面格式 (A4/Letter等)
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            # 确保目录存在
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            
            await self.page.pdf(
                path=path,
                format=format
            )
            
            return {
                "status": "success",
                "operation": "pdf",
                "data": {
                    "path": path,
                    "format": format,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            error_msg = f"生成 PDF 失败: {str(e)}"
            logger.error(error_msg)
            raise BrowserError(error_msg) from e
    
    async def evaluate(
        self,
        script: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """执行 JavaScript
        
        Args:
            script: JavaScript 代码
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            result = await self.page.evaluate(script)
            
            return {
                "status": "success",
                "operation": "evaluate",
                "data": {
                    "result": result,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"JavaScript 执行超时"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e
            
        except Exception as e:
            error_msg = f"JavaScript 执行失败: {str(e)}"
            logger.error(error_msg)
            raise BrowserError(error_msg) from e
    
    async def wait_for_selector(
        self,
        selector: str,
        state: str = "visible",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """等待元素出现
        
        Args:
            selector: 元素选择器
            state: 等待状态 (visible/hidden/attached/detached)
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            await self.page.wait_for_selector(
                selector,
                state=state,
                timeout=timeout or self.default_timeout
            )
            
            return {
                "status": "success",
                "operation": "wait_for_selector",
                "data": {
                    "selector": selector,
                    "state": state,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"等待元素超时: {selector}"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e
            
        except Exception as e:
            error_msg = f"等待元素失败: {selector} - {str(e)}"
            logger.error(error_msg)
            raise BrowserError(error_msg) from e
    
    async def get_attribute(
        self,
        selector: str,
        attribute: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取元素属性
        
        Args:
            selector: 元素选择器
            attribute: 属性名
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            value = await self.page.get_attribute(
                selector,
                attribute,
                timeout=timeout or self.default_timeout
            )
            
            return {
                "status": "success",
                "operation": "get_attribute",
                "data": {
                    "selector": selector,
                    "attribute": attribute,
                    "value": value,
                    "url": self.page.url
                }
            }
            
        except Exception as e:
            if _is_playwright_timeout(e):
                error_msg = f"获取属性超时: {selector}.{attribute}"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e
            
        except Exception as e:
            error_msg = f"获取属性失败: {selector}.{attribute} - {str(e)}"
            logger.error(error_msg)
            raise ElementNotFoundError(error_msg) from e
