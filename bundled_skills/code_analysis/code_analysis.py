"""
代码分析技能

提供代码质量分析、语法检查、复杂度分析等功能。
"""

import ast
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Set


# 技能元数据
METADATA = {
    "name": "code_analysis",
    "description": "代码分析和质量检查",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["code", "analysis", "lint", "quality"],
    "parameters": {
        "operation": {
            "type": "str",
            "required": True,
            "description": "操作类型: syntax, complexity, lint, metrics, imports"
        },
        "code": {
            "type": "str",
            "required": False,
            "description": "代码内容"
        },
        "file_path": {
            "type": "str",
            "required": False,
            "description": "代码文件路径"
        },
        "language": {
            "type": "str",
            "required": False,
            "default": "python",
            "description": "编程语言"
        }
    },
    "returns": "Dict[str, Any]"
}


async def skill(
    operation: str,
    code: Optional[str] = None,
    file_path: Optional[str] = None,
    language: str = "python"
) -> Dict[str, Any]:
    """
    执行代码分析
    
    Args:
        operation: 操作类型
        code: 代码内容
        file_path: 文件路径
        language: 编程语言
        
    Returns:
        分析结果
    """
    try:
        # 获取代码内容
        if file_path:
            try:
                code = Path(file_path).read_text(encoding='utf-8')
            except Exception as e:
                return {"success": False, "error": f"读取文件失败: {str(e)}"}
        
        if not code:
            return {"success": False, "error": "缺少代码内容"}
        
        # 根据操作类型执行
        if operation == "syntax":
            return await _check_syntax(code, language)
        elif operation == "complexity":
            return await _analyze_complexity(code, language)
        elif operation == "lint":
            return await _lint_code(code, language)
        elif operation == "metrics":
            return await _calculate_metrics(code, language)
        elif operation == "imports":
            return await _analyze_imports(code, language)
        else:
            return {
                "success": False,
                "error": f"不支持的操作: {operation}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": f"分析失败: {str(e)}"
        }


async def _check_syntax(code: str, language: str) -> Dict[str, Any]:
    """检查语法错误"""
    if language != "python":
        return {
            "success": False,
            "error": f"暂不支持 {language} 语法检查"
        }
    
    try:
        ast.parse(code)
        return {
            "success": True,
            "valid": True,
            "message": "语法正确"
        }
    except SyntaxError as e:
        return {
            "success": True,
            "valid": False,
            "error": {
                "line": e.lineno,
                "offset": e.offset,
                "message": e.msg,
                "text": e.text
            }
        }


async def _analyze_complexity(code: str, language: str) -> Dict[str, Any]:
    """分析代码复杂度"""
    if language != "python":
        return {
            "success": False,
            "error": f"暂不支持 {language} 复杂度分析"
        }
    
    try:
        tree = ast.parse(code)
        analyzer = ComplexityAnalyzer()
        analyzer.visit(tree)
        
        return {
            "success": True,
            "functions": analyzer.functions,
            "average_complexity": analyzer.average_complexity(),
            "max_complexity": analyzer.max_complexity()
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"复杂度分析失败: {str(e)}"
        }


async def _lint_code(code: str, language: str) -> Dict[str, Any]:
    """代码风格检查"""
    if language != "python":
        return {
            "success": False,
            "error": f"暂不支持 {language} 代码检查"
        }
    
    issues = []
    
    # 基本风格检查
    lines = code.split('\n')
    for i, line in enumerate(lines, 1):
        # 检查行长度
        if len(line) > 120:
            issues.append({
                "line": i,
                "type": "line_too_long",
                "message": f"行长度超过 120 字符 ({len(line)} 字符)"
            })
        
        # 检查尾随空格
        if line.endswith(' ') or line.endswith('\t'):
            issues.append({
                "line": i,
                "type": "trailing_whitespace",
                "message": "行尾有多余空格"
            })
        
        # 检查 Tab 字符
        if '\t' in line:
            issues.append({
                "line": i,
                "type": "tab_character",
                "message": "使用了 Tab 字符，建议使用空格"
            })
    
    # AST 检查
    try:
        tree = ast.parse(code)
        linter = CodeLinter()
        linter.visit(tree)
        issues.extend(linter.issues)
    except SyntaxError as e:
        logger.error(f"代码语法错误: {e}")
        pass
    except Exception as e:
        logger.error(f"代码分析失败: {e}")
        pass
    
    return {
        "success": True,
        "issues": issues,
        "count": len(issues)
    }


async def _calculate_metrics(code: str, language: str) -> Dict[str, Any]:
    """计算代码指标"""
    if language != "python":
        return {
            "success": False,
            "error": f"暂不支持 {language} 指标计算"
        }
    
    lines = code.split('\n')
    
    # 基本指标
    total_lines = len(lines)
    blank_lines = sum(1 for line in lines if not line.strip())
    comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
    code_lines = total_lines - blank_lines - comment_lines
    
    # AST 指标
    try:
        tree = ast.parse(code)
        counter = CodeCounter()
        counter.visit(tree)
        
        return {
            "success": True,
            "lines": {
                "total": total_lines,
                "code": code_lines,
                "blank": blank_lines,
                "comment": comment_lines
            },
            "functions": counter.functions,
            "classes": counter.classes,
            "imports": counter.imports,
            "complexity": counter.complexity
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"指标计算失败: {str(e)}"
        }


async def _analyze_imports(code: str, language: str) -> Dict[str, Any]:
    """分析导入依赖"""
    if language != "python":
        return {
            "success": False,
            "error": f"暂不支持 {language} 导入分析"
        }
    
    try:
        tree = ast.parse(code)
        analyzer = ImportAnalyzer()
        analyzer.visit(tree)
        
        return {
            "success": True,
            "imports": analyzer.imports,
            "from_imports": analyzer.from_imports,
            "all_modules": sorted(analyzer.all_modules),
            "count": len(analyzer.all_modules)
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"导入分析失败: {str(e)}"
        }


class ComplexityAnalyzer(ast.NodeVisitor):
    """圈复杂度分析器"""
    
    def __init__(self):
        self.functions = []
        self.current_function = None
        self.complexity = 0
    
    def visit_FunctionDef(self, node):
        old_function = self.current_function
        old_complexity = self.complexity
        
        self.current_function = node.name
        self.complexity = 1  # 基础复杂度
        
        self.generic_visit(node)
        
        self.functions.append({
            "name": node.name,
            "line": node.lineno,
            "complexity": self.complexity
        })
        
        self.current_function = old_function
        self.complexity = old_complexity
    
    def visit_If(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_For(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_ExceptHandler(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def average_complexity(self):
        if not self.functions:
            return 0
        return sum(f["complexity"] for f in self.functions) / len(self.functions)
    
    def max_complexity(self):
        if not self.functions:
            return 0
        return max(f["complexity"] for f in self.functions)


class CodeLinter(ast.NodeVisitor):
    """代码检查器"""
    
    def __init__(self):
        self.issues = []
    
    def visit_FunctionDef(self, node):
        # 检查函数名
        if not node.name.islower():
            self.issues.append({
                "line": node.lineno,
                "type": "naming",
                "message": f"函数名 '{node.name}' 应使用小写和下划线"
            })
        
        # 检查参数数量
        if len(node.args.args) > 5:
            self.issues.append({
                "line": node.lineno,
                "type": "too_many_args",
                "message": f"函数 '{node.name}' 参数过多 ({len(node.args.args)} 个)"
            })
        
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        # 检查类名
        if not node.name[0].isupper():
            self.issues.append({
                "line": node.lineno,
                "type": "naming",
                "message": f"类名 '{node.name}' 应使用驼峰命名法"
            })
        
        self.generic_visit(node)


class CodeCounter(ast.NodeVisitor):
    """代码计数器"""
    
    def __init__(self):
        self.functions = 0
        self.classes = 0
        self.imports = 0
        self.complexity = 0
    
    def visit_FunctionDef(self, node):
        self.functions += 1
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        self.classes += 1
        self.generic_visit(node)
    
    def visit_Import(self, node):
        self.imports += len(node.names)
        self.generic_visit(node)
    
    def visit_ImportFrom(self, node):
        self.imports += len(node.names)
        self.generic_visit(node)
    
    def visit_If(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_For(self, node):
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        self.complexity += 1
        self.generic_visit(node)


class ImportAnalyzer(ast.NodeVisitor):
    """导入分析器"""
    
    def __init__(self):
        self.imports = []
        self.from_imports = []
        self.all_modules: Set[str] = set()
    
    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append({
                "module": alias.name,
                "alias": alias.asname,
                "line": node.lineno
            })
            self.all_modules.add(alias.name.split('.')[0])
    
    def visit_ImportFrom(self, node):
        module = node.module or ""
        for alias in node.names:
            self.from_imports.append({
                "module": module,
                "name": alias.name,
                "alias": alias.asname,
                "line": node.lineno
            })
            if module:
                self.all_modules.add(module.split('.')[0])


# 别名
execute = skill
main = skill
