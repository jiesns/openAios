"""
Bash 命令执行技能

安全地执行 shell 命令并返回结果。
"""

import asyncio
import subprocess
from typing import Dict, Any, Optional


# 技能元数据
METADATA = {
    "name": "bash",
    "description": "执行 Bash 命令并返回结果",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["bash", "shell", "command"],
    "parameters": {
        "command": {
            "type": "str",
            "required": True,
            "description": "要执行的命令"
        },
        "cwd": {
            "type": "str",
            "required": False,
            "description": "工作目录"
        },
        "timeout": {
            "type": "int",
            "required": False,
            "default": 30,
            "description": "超时时间（秒）"
        },
        "capture_output": {
            "type": "bool",
            "required": False,
            "default": True,
            "description": "是否捕获输出"
        }
    },
    "returns": "Dict[str, Any]"
}


# 危险命令黑名单
DANGEROUS_COMMANDS = [
    "rm -rf",
    "dd if=",
    "mkfs",
    ":(){ :|:& };:",  # fork bomb
    "> /dev/sda",
    "mv /* /dev/null"
]


async def skill(
    command: str,
    cwd: Optional[str] = None,
    timeout: int = 30,
    capture_output: bool = True
) -> Dict[str, Any]:
    """
    执行 Bash 命令
    
    Args:
        command: 要执行的命令
        cwd: 工作目录
        timeout: 超时时间（秒）
        capture_output: 是否捕获输出
        
    Returns:
        包含执行结果的字典
    """
    # 安全检查
    for dangerous in DANGEROUS_COMMANDS:
        if dangerous in command:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"拒绝执行危险命令: {dangerous}",
                "returncode": -1
            }
    
    try:
        # 执行命令
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=subprocess.PIPE if capture_output else None,
            stderr=subprocess.PIPE if capture_output else None,
            cwd=cwd
        )
        
        # 等待完成（带超时）
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout
        )
        
        # 解码输出
        stdout_str = stdout.decode('utf-8', errors='replace') if stdout else ""
        stderr_str = stderr.decode('utf-8', errors='replace') if stderr else ""
        
        return {
            "success": process.returncode == 0,
            "stdout": stdout_str,
            "stderr": stderr_str,
            "returncode": process.returncode
        }
        
    except asyncio.TimeoutError:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"命令执行超时（{timeout}秒）",
            "returncode": -1
        }
    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"执行错误: {str(e)}",
            "returncode": -1
        }


# 别名
execute = skill
main = skill
