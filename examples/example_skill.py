"""
示例技能：文本处理

展示如何编写 AIOS 技能。
"""

# 技能元数据（可选）
METADATA = {
    "name": "text_processor",
    "description": "文本处理技能，支持大小写转换、反转等操作",
    "version": "1.0.0",
    "author": "AIOS Team",
    "tags": ["text", "processing", "utility"],
    "parameters": {
        "text": {
            "type": "str",
            "required": True,
            "description": "要处理的文本"
        },
        "operation": {
            "type": "str",
            "required": True,
            "description": "操作类型：upper, lower, reverse, title"
        }
    },
    "returns": "处理后的文本"
}


async def skill(text: str, operation: str) -> str:
    """
    文本处理技能
    
    Args:
        text: 要处理的文本
        operation: 操作类型（upper, lower, reverse, title）
        
    Returns:
        处理后的文本
        
    Raises:
        ValueError: 不支持的操作类型
    """
    if operation == "upper":
        return text.upper()
    elif operation == "lower":
        return text.lower()
    elif operation == "reverse":
        return text[::-1]
    elif operation == "title":
        return text.title()
    else:
        raise ValueError(f"不支持的操作类型: {operation}")


# 如果直接运行此文件，进行测试
if __name__ == "__main__":
    import asyncio
    
    async def test():
        print("测试文本处理技能:")
        print(await skill("Hello World", "upper"))
        print(await skill("Hello World", "lower"))
        print(await skill("Hello World", "reverse"))
        print(await skill("hello world", "title"))
    
    asyncio.run(test())
