"""
Git 操作技能

提供 Git 版本控制相关操作功能。
"""

import asyncio
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, List


# 技能元数据
METADATA = {
    "name": "git",
    "description": "Git 版本控制操作",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["git", "vcs", "version-control"],
    "parameters": {
        "operation": {
            "type": "str",
            "required": True,
            "description": "操作类型: status, log, diff, commit, branch, add, push, pull"
        },
        "repo_path": {
            "type": "str",
            "required": False,
            "description": "仓库路径，默认当前目录"
        },
        "message": {
            "type": "str",
            "required": False,
            "description": "提交消息（commit 操作）"
        },
        "files": {
            "type": "list",
            "required": False,
            "description": "文件列表（add 操作）"
        }
    },
    "returns": "Dict[str, Any]"
}


# 允许的 Git 命令（白名单）
ALLOWED_OPERATIONS = [
    "status", "log", "diff", "commit", "branch", 
    "add", "push", "pull", "fetch", "checkout",
    "remote", "tag", "show", "blame"
]


async def skill(
    operation: str,
    repo_path: Optional[str] = None,
    message: Optional[str] = None,
    files: Optional[List[str]] = None,
    branch: Optional[str] = None,
    limit: int = 10,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    执行 Git 操作
    
    Args:
        operation: 操作类型
        repo_path: 仓库路径
        message: 提交消息
        files: 文件列表
        branch: 分支名
        limit: 日志条数限制
        timeout: 超时时间（秒）
        
    Returns:
        操作结果
    """
    # 操作验证
    if operation not in ALLOWED_OPERATIONS:
        return {
            "success": False,
            "error": f"不支持的操作: {operation}"
        }
    
    # 检查仓库路径
    if repo_path:
        repo = Path(repo_path).resolve()
        if not repo.exists():
            return {"success": False, "error": "仓库路径不存在"}
    else:
        repo = Path.cwd()
    
    # 检查是否是 Git 仓库
    if not (repo / ".git").exists():
        return {
            "success": False,
            "error": "不是有效的 Git 仓库"
        }
    
    try:
        # 根据操作类型执行
        if operation == "status":
            return await _git_status(repo, timeout)
        elif operation == "log":
            return await _git_log(repo, limit, timeout)
        elif operation == "diff":
            return await _git_diff(repo, files, timeout)
        elif operation == "commit":
            return await _git_commit(repo, message, timeout)
        elif operation == "branch":
            return await _git_branch(repo, branch, timeout)
        elif operation == "add":
            return await _git_add(repo, files, timeout)
        elif operation == "push":
            return await _git_push(repo, timeout)
        elif operation == "pull":
            return await _git_pull(repo, timeout)
        elif operation == "fetch":
            return await _git_fetch(repo, timeout)
        elif operation == "remote":
            return await _git_remote(repo, timeout)
        else:
            return {
                "success": False,
                "error": f"操作 {operation} 尚未实现"
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"操作失败: {str(e)}"
        }


async def _run_git_command(
    repo: Path,
    args: List[str],
    timeout: int
) -> Dict[str, Any]:
    """运行 Git 命令"""
    try:
        process = await asyncio.create_subprocess_exec(
            "git", *args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(repo)
        )
        
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout
        )
        
        stdout_str = stdout.decode('utf-8', errors='replace')
        stderr_str = stderr.decode('utf-8', errors='replace')
        
        return {
            "success": process.returncode == 0,
            "stdout": stdout_str,
            "stderr": stderr_str,
            "returncode": process.returncode
        }
    except asyncio.TimeoutError:
        return {
            "success": False,
            "error": f"命令执行超时（{timeout}秒）"
        }
    except FileNotFoundError:
        return {
            "success": False,
            "error": "Git 未安装或不在 PATH 中"
        }


async def _git_status(repo: Path, timeout: int) -> Dict[str, Any]:
    """获取仓库状态"""
    result = await _run_git_command(repo, ["status", "--porcelain"], timeout)
    
    if not result["success"]:
        return result
    
    # 解析状态
    lines = result["stdout"].strip().split('\n')
    files = {
        "modified": [],
        "added": [],
        "deleted": [],
        "untracked": []
    }
    
    for line in lines:
        if not line:
            continue
        status = line[:2]
        filename = line[3:]
        
        if status == "??":
            files["untracked"].append(filename)
        elif "M" in status:
            files["modified"].append(filename)
        elif "A" in status:
            files["added"].append(filename)
        elif "D" in status:
            files["deleted"].append(filename)
    
    return {
        "success": True,
        "files": files,
        "clean": all(not v for v in files.values())
    }


async def _git_log(repo: Path, limit: int, timeout: int) -> Dict[str, Any]:
    """获取提交日志"""
    args = [
        "log",
        f"-{limit}",
        "--pretty=format:%H|%an|%ae|%ad|%s",
        "--date=iso"
    ]
    
    result = await _run_git_command(repo, args, timeout)
    
    if not result["success"]:
        return result
    
    # 解析日志
    commits = []
    for line in result["stdout"].strip().split('\n'):
        if not line:
            continue
        parts = line.split('|')
        if len(parts) == 5:
            commits.append({
                "hash": parts[0],
                "author": parts[1],
                "email": parts[2],
                "date": parts[3],
                "message": parts[4]
            })
    
    return {
        "success": True,
        "commits": commits,
        "count": len(commits)
    }


async def _git_diff(
    repo: Path,
    files: Optional[List[str]],
    timeout: int
) -> Dict[str, Any]:
    """获取差异"""
    args = ["diff"]
    if files:
        args.extend(files)
    
    result = await _run_git_command(repo, args, timeout)
    
    if not result["success"]:
        return result
    
    return {
        "success": True,
        "diff": result["stdout"],
        "has_changes": bool(result["stdout"].strip())
    }


async def _git_commit(
    repo: Path,
    message: Optional[str],
    timeout: int
) -> Dict[str, Any]:
    """提交更改"""
    if not message:
        return {"success": False, "error": "缺少提交消息"}
    
    result = await _run_git_command(
        repo,
        ["commit", "-m", message],
        timeout
    )
    
    return result


async def _git_branch(
    repo: Path,
    branch: Optional[str],
    timeout: int
) -> Dict[str, Any]:
    """分支操作"""
    if branch:
        # 创建或切换分支
        result = await _run_git_command(
            repo,
            ["checkout", "-b", branch],
            timeout
        )
    else:
        # 列出分支
        result = await _run_git_command(
            repo,
            ["branch", "-a"],
            timeout
        )
        
        if result["success"]:
            branches = []
            current = None
            for line in result["stdout"].split('\n'):
                line = line.strip()
                if not line:
                    continue
                if line.startswith('*'):
                    current = line[2:].strip()
                    branches.append(current)
                else:
                    branches.append(line)
            
            result["branches"] = branches
            result["current"] = current
    
    return result


async def _git_add(
    repo: Path,
    files: Optional[List[str]],
    timeout: int
) -> Dict[str, Any]:
    """添加文件到暂存区"""
    if not files:
        files = ["."]
    
    result = await _run_git_command(
        repo,
        ["add"] + files,
        timeout
    )
    
    return result


async def _git_push(repo: Path, timeout: int) -> Dict[str, Any]:
    """推送到远程"""
    result = await _run_git_command(
        repo,
        ["push"],
        timeout
    )
    
    return result


async def _git_pull(repo: Path, timeout: int) -> Dict[str, Any]:
    """从远程拉取"""
    result = await _run_git_command(
        repo,
        ["pull"],
        timeout
    )
    
    return result


async def _git_fetch(repo: Path, timeout: int) -> Dict[str, Any]:
    """获取远程更新"""
    result = await _run_git_command(
        repo,
        ["fetch"],
        timeout
    )
    
    return result


async def _git_remote(repo: Path, timeout: int) -> Dict[str, Any]:
    """获取远程仓库信息"""
    result = await _run_git_command(
        repo,
        ["remote", "-v"],
        timeout
    )
    
    if result["success"]:
        remotes = {}
        for line in result["stdout"].split('\n'):
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                name = parts[0]
                url = parts[1]
                if name not in remotes:
                    remotes[name] = url
        
        result["remotes"] = remotes
    
    return result


# 别名
execute = skill
main = skill
