"""
网络搜索技能

提供网络搜索和网页内容获取功能。
"""

import asyncio
import json
from typing import Dict, Any, Optional, List
from urllib.parse import quote_plus, urlparse
import re


# 技能元数据
METADATA = {
    "name": "web_search",
    "description": "网络搜索和网页内容获取",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["web", "search", "http", "internet"],
    "parameters": {
        "operation": {
            "type": "str",
            "required": True,
            "description": "操作类型: search, fetch, parse"
        },
        "query": {
            "type": "str",
            "required": False,
            "description": "搜索查询（search 操作）"
        },
        "url": {
            "type": "str",
            "required": False,
            "description": "网页 URL（fetch/parse 操作）"
        },
        "max_results": {
            "type": "int",
            "required": False,
            "default": 10,
            "description": "最大结果数"
        }
    },
    "returns": "Dict[str, Any]"
}


# URL 白名单模式（可配置）
ALLOWED_DOMAINS = [
    r".*\.github\.com",
    r".*\.stackoverflow\.com",
    r".*\.wikipedia\.org",
    r".*\.python\.org",
    r".*\.npmjs\.com",
    r".*\.pypi\.org"
]


async def skill(
    operation: str,
    query: Optional[str] = None,
    url: Optional[str] = None,
    max_results: int = 10,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    执行网络搜索操作
    
    Args:
        operation: 操作类型（search, fetch, parse）
        query: 搜索查询
        url: 网页 URL
        max_results: 最大结果数
        timeout: 超时时间（秒）
        
    Returns:
        操作结果
    """
    try:
        if operation == "search":
            return await _search(query, max_results, timeout)
        elif operation == "fetch":
            return await _fetch_url(url, timeout)
        elif operation == "parse":
            return await _parse_html(url, timeout)
        else:
            return {
                "success": False,
                "error": f"不支持的操作: {operation}"
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"操作失败: {str(e)}"
        }


async def _search(query: Optional[str], max_results: int, timeout: int) -> Dict[str, Any]:
    """
    执行网络搜索
    
    使用 DuckDuckGo 或其他搜索引擎 API
    """
    if not query:
        return {"success": False, "error": "缺少搜索查询"}
    
    try:
        # 尝试导入搜索库
        try:
            from duckduckgo_search import DDGS
            has_ddgs = True
        except ImportError:
            has_ddgs = False
        
        if has_ddgs:
            # 使用 DuckDuckGo 搜索
            results = []
            with DDGS() as ddgs:
                search_results = ddgs.text(query, max_results=max_results)
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", "")
                    })
            
            return {
                "success": True,
                "query": query,
                "results": results,
                "count": len(results)
            }
        else:
            # 降级方案：使用简单的 HTTP 请求
            return await _simple_search(query, max_results, timeout)
            
    except Exception as e:
        return {
            "success": False,
            "error": f"搜索失败: {str(e)}"
        }


async def _simple_search(query: str, max_results: int, timeout: int) -> Dict[str, Any]:
    """
    简单搜索实现（降级方案）
    """
    try:
        import aiohttp
        
        # 使用 DuckDuckGo HTML 版本
        encoded_query = quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=timeout) as response:
                if response.status != 200:
                    return {
                        "success": False,
                        "error": f"HTTP 错误: {response.status}"
                    }
                
                html = await response.text()
                results = _parse_search_results(html, max_results)
                
                return {
                    "success": True,
                    "query": query,
                    "results": results,
                    "count": len(results)
                }
    except Exception as e:
        return {
            "success": False,
            "error": f"搜索请求失败: {str(e)}",
            "hint": "建议安装 duckduckgo-search 库: pip install duckduckgo-search"
        }


async def _fetch_url(url: Optional[str], timeout: int) -> Dict[str, Any]:
    """
    获取网页内容
    """
    if not url:
        return {"success": False, "error": "缺少 URL 参数"}
    
    # URL 安全检查
    if not _is_safe_url(url):
        return {
            "success": False,
            "error": "URL 不在允许的域名列表中"
        }
    
    try:
        import aiohttp
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=timeout) as response:
                if response.status != 200:
                    return {
                        "success": False,
                        "error": f"HTTP 错误: {response.status}"
                    }
                
                content = await response.text()
                
                return {
                    "success": True,
                    "url": url,
                    "content": content,
                    "size": len(content),
                    "content_type": response.headers.get("Content-Type", "")
                }
    except Exception as e:
        return {
            "success": False,
            "error": f"获取失败: {str(e)}"
        }


async def _parse_html(url: Optional[str], timeout: int) -> Dict[str, Any]:
    """
    解析 HTML 内容
    """
    # 先获取内容
    fetch_result = await _fetch_url(url, timeout)
    if not fetch_result.get("success"):
        return fetch_result
    
    try:
        from bs4 import BeautifulSoup
        has_bs4 = True
    except ImportError:
        has_bs4 = False
    
    if not has_bs4:
        return {
            "success": False,
            "error": "需要安装 beautifulsoup4: pip install beautifulsoup4"
        }
    
    try:
        soup = BeautifulSoup(fetch_result["content"], "html.parser")
        
        # 提取主要内容
        title = soup.title.string if soup.title else ""
        
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 获取文本
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        text = "\n".join(line for line in lines if line)
        
        # 提取链接
        links = [{"text": a.get_text(), "href": a.get("href")} 
                 for a in soup.find_all("a", href=True)[:20]]
        
        return {
            "success": True,
            "url": url,
            "title": title,
            "text": text[:5000],  # 限制长度
            "links": links
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"解析失败: {str(e)}"
        }


def _is_safe_url(url: str) -> bool:
    """检查 URL 是否安全"""
    try:
        parsed = urlparse(url)
        
        # 必须是 HTTP/HTTPS
        if parsed.scheme not in ["http", "https"]:
            return False
        
        # 检查域名白名单
        domain = parsed.netloc
        for pattern in ALLOWED_DOMAINS:
            if re.match(pattern, domain):
                return True
        
        # 默认允许（可根据需要修改为默认拒绝）
        return True
    except Exception as e:
        logger.error(f"检查内容合规性失败: {e}")
        return False


def _parse_search_results(html: str, max_results: int) -> List[Dict[str, str]]:
    """从 HTML 中解析搜索结果"""
    results = []
    
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        
        # 查找结果项
        for result in soup.find_all("div", class_="result")[:max_results]:
            title_elem = result.find("a", class_="result__a")
            snippet_elem = result.find("a", class_="result__snippet")
            
            if title_elem:
                results.append({
                    "title": title_elem.get_text(strip=True),
                    "url": title_elem.get("href", ""),
                    "snippet": snippet_elem.get_text(strip=True) if snippet_elem else ""
                })
    except Exception as e:
        logger.error(f"解析搜索结果失败: {e}")
        pass
    
    return results


# 别名
execute = skill
main = skill
