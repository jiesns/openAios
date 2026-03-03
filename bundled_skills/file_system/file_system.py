"""
文件系统操作技能

提供安全的文件系统操作功能。
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional, List


# 技能元数据
METADATA = {
    "name": "file_system",
    "description": "文件系统操作（读取、写入、列出等）",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["file", "filesystem", "io"],
    "parameters": {
        "operation": {
            "type": "str",
            "required": True,
            "description": "操作类型: read, write, list, exists, mkdir, delete, info"
        },
        "path": {
            "type": "str",
            "required": True,
            "description": "文件或目录路径"
        }
    },
    "returns": "Dict[str, Any]"
}


# 最大文件大小（10MB）
MAX_FILE_SIZE = 10 * 1024 * 1024


async def skill(
    operation: str,
    path: str,
    content: Optional[str] = None,
    append: bool = False,
    recursive: bool = False,
    parents: bool = True
) -> Dict[str, Any]:
    """
    执行文件系统操作
    
    Args:
        operation: 操作类型
        path: 文件/目录路径
        content: 文件内容（write 操作）
        append: 是否追加（write 操作）
        recursive: 是否递归（list 操作）
        parents: 是否创建父目录（mkdir 操作）
        
    Returns:
        操作结果
    """
    try:
        file_path = Path(path).resolve()
        
        # 安全检查：防止访问敏感目录
        sensitive_dirs = ["/etc", "/sys", "/proc", "C:\\Windows", "C:\\System32"]
        for sensitive in sensitive_dirs:
            if str(file_path).startswith(sensitive):
                return {
                    "success": False,
                    "error": f"拒绝访问敏感目录: {sensitive}"
                }
        
        # 根据操作类型执行
        if operation == "read":
            return await _read_file(file_path)
        elif operation == "write":
            return await _write_file(file_path, content, append)
        elif operation == "list":
            return await _list_directory(file_path, recursive)
        elif operation == "exists":
            return await _check_exists(file_path)
        elif operation == "mkdir":
            return await _make_directory(file_path, parents)
        elif operation == "delete":
            return await _delete_path(file_path)
        elif operation == "info":
            return await _get_info(file_path)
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


async def _read_file(path: Path) -> Dict[str, Any]:
    """读取文件"""
    if not path.exists():
        return {"success": False, "error": "文件不存在"}
    
    if not path.is_file():
        return {"success": False, "error": "不是文件"}
    
    # 检查文件大小
    if path.stat().st_size > MAX_FILE_SIZE:
        return {"success": False, "error": f"文件过大（最大 {MAX_FILE_SIZE} 字节）"}
    
    try:
        content = path.read_text(encoding='utf-8')
        return {
            "success": True,
            "content": content,
            "size": path.stat().st_size
        }
    except UnicodeDecodeError:
        # 尝试二进制读取
        content = path.read_bytes()
        return {
            "success": True,
            "content": content.hex(),
            "size": len(content),
            "binary": True
        }


async def _write_file(path: Path, content: Optional[str], append: bool) -> Dict[str, Any]:
    """写入文件"""
    if content is None:
        return {"success": False, "error": "缺少内容参数"}
    
    try:
        # 确保父目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        
        mode = 'a' if append else 'w'
        path.write_text(content, encoding='utf-8')
        
        return {
            "success": True,
            "path": str(path),
            "size": path.stat().st_size
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def _list_directory(path: Path, recursive: bool) -> Dict[str, Any]:
    """列出目录"""
    if not path.exists():
        return {"success": False, "error": "目录不存在"}
    
    if not path.is_dir():
        return {"success": False, "error": "不是目录"}
    
    try:
        if recursive:
            items = [str(p.relative_to(path)) for p in path.rglob("*")]
        else:
            items = [p.name for p in path.iterdir()]
        
        return {
            "success": True,
            "items": sorted(items),
            "count": len(items)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def _check_exists(path: Path) -> Dict[str, Any]:
    """检查存在"""
    return {
        "success": True,
        "exists": path.exists(),
        "is_file": path.is_file() if path.exists() else False,
        "is_dir": path.is_dir() if path.exists() else False
    }


async def _make_directory(path: Path, parents: bool) -> Dict[str, Any]:
    """创建目录"""
    try:
        path.mkdir(parents=parents, exist_ok=True)
        return {
            "success": True,
            "path": str(path)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def _delete_path(path: Path) -> Dict[str, Any]:
    """删除文件/目录"""
    if not path.exists():
        return {"success": False, "error": "路径不存在"}
    
    try:
        if path.is_file():
            path.unlink()
        elif path.is_dir():
            import shutil
            shutil.rmtree(path)
        
        return {
            "success": True,
            "path": str(path)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


async def _get_info(path: Path) -> Dict[str, Any]:
    """获取文件信息"""
    if not path.exists():
        return {"success": False, "error": "路径不存在"}
    
    try:
        stat = path.stat()
        return {
            "success": True,
            "path": str(path),
            "name": path.name,
            "size": stat.st_size,
            "is_file": path.is_file(),
            "is_dir": path.is_dir(),
            "created": stat.st_ctime,
            "modified": stat.st_mtime,
            "accessed": stat.st_atime
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# 别名
execute = skill
main = skill
