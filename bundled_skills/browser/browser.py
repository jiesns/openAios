"""浏览器控制技能

基于 Playwright 的浏览器自动化功能。
"""

import asyncio
import logging
from typing import Dict, Any, Optional

from aios.browser.manager import BrowserSessionManager
from aios.browser.security import SecurityManager
from aios.browser.operations import BrowserOperations
from aios.browser.exceptions import BrowserError

logger = logging.getLogger(__name__)


class BrowserSkill:
    """浏览器控制技能
    
    提供浏览器自动化操作，包括：
    - 页面导航
    - 元素交互
    - 内容提取
    - 截图和 PDF 生成
    - JavaScript 执行
    """
    
    def __init__(
        self,
        browser_type: str = "chromium",
        headless: bool = True,
        max_sessions: int = 3,
        idle_timeout: int = 300,
        enable_whitelist: bool = False,
        url_whitelist: Optional[list] = None
    ):
        """初始化浏览器技能
        
        Args:
            browser_type: 浏览器类型 (chromium/firefox/webkit)
            headless: 是否无头模式
            max_sessions: 最大会话数
            idle_timeout: 空闲超时时间（秒）
            enable_whitelist: 是否启用 URL 白名单
            url_whitelist: URL 白名单列表
        """
        self.session_manager = BrowserSessionManager(
            browser_type=browser_type,
            headless=headless,
            max_sessions=max_sessions,
            idle_timeout=idle_timeout
        )
        
        self.security_manager = SecurityManager(
            url_whitelist=url_whitelist or [],
            enable_whitelist=enable_whitelist
        )
        
        self._initialized = False
    
    async def initialize(self) -> None:
        """初始化技能"""
        if not self._initialized:
            await self.session_manager.initialize()
            self._initialized = True
            logger.info("浏览器技能已初始化")
    
    async def navigate(
        self,
        url: str,
        session_id: str = "default",
        wait_until: str = "load"
    ) -> Dict[str, Any]:
        """导航到 URL
        
        Args:
            url: 目标 URL
            session_id: 会话 ID
            wait_until: 等待条件 (load/domcontentloaded/networkidle)
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.navigate(url, wait_until=wait_until)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "navigate",
                "error": str(e)
            }
    
    async def click(
        self,
        selector: str,
        session_id: str = "default",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """点击元素
        
        Args:
            selector: 元素选择器 (CSS 或 XPath)
            session_id: 会话 ID
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.click(selector, timeout=timeout)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "click",
                "error": str(e)
            }
    
    async def fill(
        self,
        selector: str,
        text: str,
        session_id: str = "default",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """填写输入框
        
        Args:
            selector: 元素选择器
            text: 输入文本
            session_id: 会话 ID
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.fill(selector, text, timeout=timeout)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "fill",
                "error": str(e)
            }
    
    async def get_text(
        self,
        selector: str,
        session_id: str = "default",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """获取元素文本
        
        Args:
            selector: 元素选择器
            session_id: 会话 ID
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.get_text(selector, timeout=timeout)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "get_text",
                "error": str(e)
            }
    
    async def screenshot(
        self,
        path: str,
        session_id: str = "default",
        full_page: bool = False,
        selector: Optional[str] = None
    ) -> Dict[str, Any]:
        """截图
        
        Args:
            path: 保存路径
            session_id: 会话 ID
            full_page: 是否全页面截图
            selector: 元素选择器（截取特定元素）
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.screenshot(
                path=path,
                full_page=full_page,
                selector=selector
            )
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "screenshot",
                "error": str(e)
            }
    
    async def pdf(
        self,
        path: str,
        session_id: str = "default",
        format: str = "A4"
    ) -> Dict[str, Any]:
        """生成 PDF
        
        Args:
            path: 保存路径
            session_id: 会话 ID
            format: 页面格式 (A4/Letter等)
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.pdf(path=path, format=format)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "pdf",
                "error": str(e)
            }
    
    async def evaluate(
        self,
        script: str,
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """执行 JavaScript
        
        Args:
            script: JavaScript 代码
            session_id: 会话 ID
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.evaluate(script)
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "evaluate",
                "error": str(e)
            }
    
    async def wait_for_selector(
        self,
        selector: str,
        session_id: str = "default",
        state: str = "visible",
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """等待元素出现
        
        Args:
            selector: 元素选择器
            session_id: 会话 ID
            state: 等待状态 (visible/hidden/attached/detached)
            timeout: 超时时间（毫秒）
            
        Returns:
            操作结果
        """
        try:
            if not self._initialized:
                await self.initialize()
            
            session = await self.session_manager.get_session(session_id)
            ops = BrowserOperations(session.page, self.security_manager)
            
            result = await ops.wait_for_selector(
                selector,
                state=state,
                timeout=timeout
            )
            return result
            
        except BrowserError as e:
            return {
                "status": "error",
                "operation": "wait_for_selector",
                "error": str(e)
            }
    
    async def get_stats(self) -> Dict[str, Any]:
        """获取统计信息
        
        Returns:
            统计信息
        """
        return self.session_manager.get_stats()
    
    async def close_session(
        self,
        session_id: str = "default",
        save_state: bool = True
    ) -> Dict[str, Any]:
        """关闭会话
        
        Args:
            session_id: 会话 ID
            save_state: 是否保存状态
            
        Returns:
            操作结果
        """
        try:
            success = await self.session_manager.close_session(
                session_id,
                save_state=save_state
            )
            
            return {
                "status": "success" if success else "error",
                "operation": "close_session",
                "data": {
                    "session_id": session_id,
                    "closed": success
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "operation": "close_session",
                "error": str(e)
            }
    
    async def shutdown(self) -> None:
        """关闭技能"""
        await self.session_manager.shutdown()
        self._initialized = False
        logger.info("浏览器技能已关闭")


# 创建全局实例
browser_skill = BrowserSkill()


# 导出技能方法
async def navigate(url: str, **kwargs) -> Dict[str, Any]:
    """导航到 URL"""
    return await browser_skill.navigate(url, **kwargs)


async def click(selector: str, **kwargs) -> Dict[str, Any]:
    """点击元素"""
    return await browser_skill.click(selector, **kwargs)


async def fill(selector: str, text: str, **kwargs) -> Dict[str, Any]:
    """填写输入框"""
    return await browser_skill.fill(selector, text, **kwargs)


async def get_text(selector: str, **kwargs) -> Dict[str, Any]:
    """获取元素文本"""
    return await browser_skill.get_text(selector, **kwargs)


async def screenshot(path: str, **kwargs) -> Dict[str, Any]:
    """截图"""
    return await browser_skill.screenshot(path, **kwargs)


async def pdf(path: str, **kwargs) -> Dict[str, Any]:
    """生成 PDF"""
    return await browser_skill.pdf(path, **kwargs)


async def evaluate(script: str, **kwargs) -> Dict[str, Any]:
    """执行 JavaScript"""
    return await browser_skill.evaluate(script, **kwargs)


async def wait_for_selector(selector: str, **kwargs) -> Dict[str, Any]:
    """等待元素出现"""
    return await browser_skill.wait_for_selector(selector, **kwargs)
