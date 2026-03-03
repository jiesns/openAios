"""浏览器会话管理"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.async_api import Browser, BrowserContext, Page


class BrowserSession:
    """浏览器会话
    
    管理单个浏览器实例的生命周期和状态。
    """
    
    def __init__(
        self,
        session_id: str,
        browser: "Browser",
        context: "BrowserContext",
        page: "Page"
    ):
        """初始化浏览器会话
        
        Args:
            session_id: 会话 ID
            browser: Playwright 浏览器实例
            context: 浏览器上下文
            page: 页面对象
        """
        self.session_id = session_id
        self.browser = browser
        self.context = context
        self.page = page
        self.created_at = datetime.now()
        self.last_used = datetime.now()
    
    async def save_state(self, path: Path) -> None:
        """保存会话状态到文件
        
        保存 cookies 和 localStorage 到 JSON 文件。
        
        Args:
            path: 保存路径
        """
        # 确保目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # 获取 cookies
        cookies = await self.context.cookies()
        
        # 获取 localStorage（通过 JavaScript）
        local_storage = await self.page.evaluate("""
            () => {
                const storage = {};
                for (let i = 0; i < localStorage.length; i++) {
                    const key = localStorage.key(i);
                    storage[key] = localStorage.getItem(key);
                }
                return storage;
            }
        """)
        
        # 构建状态数据
        state = {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "last_used": self.last_used.isoformat(),
            "cookies": cookies,
            "localStorage": local_storage,
            "url": self.page.url
        }
        
        # 保存到文件
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    
    async def load_state(self, path: Path) -> None:
        """从文件加载会话状态
        
        Args:
            path: 状态文件路径
        """
        if not path.exists():
            return
        
        # 读取状态文件
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        # 恢复 cookies
        if state.get("cookies"):
            await self.context.add_cookies(state["cookies"])
        
        # 恢复 localStorage
        if state.get("localStorage"):
            await self.page.evaluate("""
                (storage) => {
                    for (const [key, value] of Object.entries(storage)) {
                        localStorage.setItem(key, value);
                    }
                }
            """, state["localStorage"])
        
        # 恢复 URL
        if state.get("url") and state["url"] != "about:blank":
            try:
                await self.page.goto(state["url"], wait_until="domcontentloaded")
            except Exception:
                # 如果导航失败，忽略错误
                pass
    
    def is_idle(self, timeout: int) -> bool:
        """检查会话是否空闲
        
        Args:
            timeout: 空闲超时时间（秒）
            
        Returns:
            是否空闲
        """
        idle_seconds = (datetime.now() - self.last_used).total_seconds()
        return idle_seconds > timeout
    
    def update_last_used(self) -> None:
        """更新最后使用时间"""
        self.last_used = datetime.now()
    
    async def close(self) -> None:
        """关闭会话
        
        关闭页面、上下文和浏览器实例。
        """
        try:
            if self.page and not self.page.is_closed():
                await self.page.close()
        except Exception:
            pass
        
        try:
            if self.context:
                await self.context.close()
        except Exception:
            pass
        
        try:
            if self.browser and self.browser.is_connected():
                await self.browser.close()
        except Exception:
            pass
    
    def __repr__(self) -> str:
        """字符串表示"""
        return (
            f"BrowserSession(id={self.session_id}, "
            f"created={self.created_at.isoformat()}, "
            f"last_used={self.last_used.isoformat()})"
        )
