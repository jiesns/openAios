"""浏览器控制技能"""

from bundled_skills.browser.browser import (
    BrowserSkill,
    browser_skill,
    navigate,
    click,
    fill,
    get_text,
    screenshot,
    pdf,
    evaluate,
    wait_for_selector,
)

__all__ = [
    "BrowserSkill",
    "browser_skill",
    "navigate",
    "click",
    "fill",
    "get_text",
    "screenshot",
    "pdf",
    "evaluate",
    "wait_for_selector",
]
