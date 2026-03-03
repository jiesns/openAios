"""浏览器会话管理器"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Literal, TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.async_api import Playwright

from aios.browser.session import BrowserSession
from aios.browser.exceptions import SessionError, ResourceLimitError

logger = logging.getLogger(__name__)

BrowserType = Literal["chromium", "firefox", "webkit"]


class BrowserSessionManager:
    """浏览器会话管理器
    
    管理多个浏览器会话的生命周期，支持会话复用和资源限制。
    """
    
    def __init__(
        self,
        browser_type: BrowserType = "chromium",
        headless: bool = True,
        max_sessions: int = 3,
        idle_timeout: int = 300,
        state_dir: Optional[Path] = None
    ):
        """初始化会话管理器
        
        Args:
            browser_type: 浏览器类型 (chromium/firefox/webkit)
            headless: 是否无头模式
            max_sessions: 最大会话数
            idle_timeout: 空闲超时时间（秒）
            state_dir: 状态保存目录
        """
        self.browser_type = browser_type
        self.headless = headless
        self.max_sessions = max_sessions
        self.idle_timeout = idle_timeout
        self.state_dir = state_dir or Path("data/browser_sessions")
        
        self._sessions: Dict[str, BrowserSession] = {}
        self._playwright: Optional["Playwright"] = None
        self._cleanup_task: Optional[asyncio.Task] = None
        self._initialized = False
    
    async def initialize(self) -> None:
        """初始化 Playwright"""
        if self._initialized:
            return
        
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            raise ImportError(
                "Playwright 未安装。请运行: pip install playwright"
            )
        
        logger.info("初始化 Playwright...")
        self._playwright = await async_playwright().start()
        
        # 启动清理任务
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        
        self._initialized = True
        logger.info("Playwright 初始化完成")
    
    async def get_session(self, session_id: str = "default") -> BrowserSession:
        """获取或创建浏览器会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            BrowserSession 实例
            
        Raises:
            ResourceLimitError: 超过最大会话数限制
        """
        if not self._initialized:
            await self.initialize()
        
        # 检查现有会话
        if session_id in self._sessions:
            session = self._sessions[session_id]
            session.update_last_used()
            logger.debug(f"复用会话: {session_id}")
            return session
        
        # 检查资源限制
        if len(self._sessions) >= self.max_sessions:
            # 尝试清理空闲会话
            cleaned = await self.cleanup_idle_sessions()
            if cleaned == 0 and len(self._sessions) >= self.max_sessions:
                raise ResourceLimitError(
                    f"已达到最大会话数限制: {self.max_sessions}"
                )
        
        # 创建新会话
        logger.info(f"创建新会话: {session_id}")
        session = await self._create_session(session_id)
        self._sessions[session_id] = session
        
        return session
    
    async def _create_session(self, session_id: str) -> BrowserSession:
        """创建新的浏览器会话
        
        Args:
            session_id: 会话 ID
            
        Returns:
            BrowserSession 实例
        """
        # 获取浏览器类型
        if self.browser_type == "chromium":
            browser_launcher = self._playwright.chromium
        elif self.browser_type == "firefox":
            browser_launcher = self._playwright.firefox
        elif self.browser_type == "webkit":
            browser_launcher = self._playwright.webkit
        else:
            raise ValueError(f"不支持的浏览器类型: {self.browser_type}")
        
        # 启动浏览器
        browser = await browser_launcher.launch(headless=self.headless)
        
        # 创建上下文
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        # 创建页面
        page = await context.new_page()
        
        # 创建会话对象
        session = BrowserSession(
            session_id=session_id,
            browser=browser,
            context=context,
            page=page
        )
        
        # 尝试加载持久化状态
        state_path = self.state_dir / f"{session_id}.json"
        if state_path.exists():
            try:
                await session.load_state(state_path)
                logger.info(f"已加载会话状态: {session_id}")
            except Exception as e:
                logger.warning(f"加载会话状态失败: {e}")
        
        return session
    
    async def close_session(self, session_id: str, save_state: bool = True) -> bool:
        """关闭会话
        
        Args:
            session_id: 会话 ID
            save_state: 是否保存状态
            
        Returns:
            是否成功关闭
        """
        if session_id not in self._sessions:
            return False
        
        session = self._sessions[session_id]
        
        # 保存状态
        if save_state:
            try:
                state_path = self.state_dir / f"{session_id}.json"
                await session.save_state(state_path)
                logger.info(f"已保存会话状态: {session_id}")
            except Exception as e:
                logger.warning(f"保存会话状态失败: {e}")
        
        # 关闭会话
        await session.close()
        del self._sessions[session_id]
        
        logger.info(f"已关闭会话: {session_id}")
        return True
    
    async def close_all_sessions(self) -> None:
        """关闭所有会话"""
        logger.info("关闭所有会话...")
        
        session_ids = list(self._sessions.keys())
        for session_id in session_ids:
            await self.close_session(session_id)
        
        logger.info(f"已关闭 {len(session_ids)} 个会话")
    
    async def cleanup_idle_sessions(self) -> int:
        """清理空闲会话
        
        Returns:
            清理的会话数
        """
        cleaned = 0
        session_ids = list(self._sessions.keys())
        
        for session_id in session_ids:
            session = self._sessions[session_id]
            if session.is_idle(self.idle_timeout):
                await self.close_session(session_id)
                cleaned += 1
                logger.info(f"清理空闲会话: {session_id}")
        
        return cleaned
    
    async def _cleanup_loop(self) -> None:
        """后台清理循环"""
        while True:
            try:
                await asyncio.sleep(60)  # 每分钟检查一次
                cleaned = await self.cleanup_idle_sessions()
                if cleaned > 0:
                    logger.info(f"自动清理了 {cleaned} 个空闲会话")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"清理循环出错: {e}")
    
    async def shutdown(self) -> None:
        """关闭管理器"""
        logger.info("关闭浏览器会话管理器...")
        
        # 取消清理任务
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # 关闭所有会话
        await self.close_all_sessions()
        
        # 关闭 Playwright
        if self._playwright:
            await self._playwright.stop()
            self._playwright = None
        
        self._initialized = False
        logger.info("浏览器会话管理器已关闭")
    
    def get_stats(self) -> Dict:
        """获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "total_sessions": len(self._sessions),
            "max_sessions": self.max_sessions,
            "browser_type": self.browser_type,
            "headless": self.headless,
            "idle_timeout": self.idle_timeout,
            "sessions": [
                {
                    "id": session.session_id,
                    "created_at": session.created_at.isoformat(),
                    "last_used": session.last_used.isoformat(),
                    "idle_seconds": (datetime.now() - session.last_used).total_seconds()
                }
                for session in self._sessions.values()
            ]
        }
    
    def __repr__(self) -> str:
        """字符串表示"""
        return (
            f"BrowserSessionManager("
            f"type={self.browser_type}, "
            f"sessions={len(self._sessions)}/{self.max_sessions})"
        )
