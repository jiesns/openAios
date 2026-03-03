"""配对消息模板"""

from typing import Dict


class MessageTemplates:
    """配对消息模板
    
    管理配对相关的消息模板，支持多语言。
    """
    
    # 中文模板
    TEMPLATES_ZH = {
        "pairing_request": (
            "👋 你好！\n\n"
            "你的配对码是：**{code}**\n\n"
            "请将此配对码发送给管理员以获得访问权限。\n"
            "配对码有效期为 24 小时。\n\n"
            "等待管理员批准后，你就可以与我对话了。"
        ),
        "pairing_pending": (
            "⏳ 你的配对请求正在等待批准。\n\n"
            "配对码：**{code}**\n\n"
            "请耐心等待管理员处理。"
        ),
        "approval": (
            "✅ 欢迎！你的配对请求已被批准。\n\n"
            "现在你可以自由地与我对话了。有什么我可以帮助你的吗？"
        ),
        "rejection": (
            "❌ 抱歉，你的配对请求已被拒绝。\n\n"
            "如有疑问，请联系管理员。"
        ),
        "closed": (
            "🔒 此通道当前处于关闭模式。\n\n"
            "只有白名单用户可以访问。如需帮助，请联系管理员。"
        )
    }
    
    # 英文模板
    TEMPLATES_EN = {
        "pairing_request": (
            "👋 Hello!\n\n"
            "Your pairing code is: **{code}**\n\n"
            "Please send this code to the administrator to get access.\n"
            "The code is valid for 24 hours.\n\n"
            "Once approved, you'll be able to chat with me."
        ),
        "pairing_pending": (
            "⏳ Your pairing request is pending approval.\n\n"
            "Pairing code: **{code}**\n\n"
            "Please wait for the administrator to process your request."
        ),
        "approval": (
            "✅ Welcome! Your pairing request has been approved.\n\n"
            "You can now chat with me freely. How can I help you?"
        ),
        "rejection": (
            "❌ Sorry, your pairing request has been rejected.\n\n"
            "If you have questions, please contact the administrator."
        ),
        "closed": (
            "🔒 This channel is currently in closed mode.\n\n"
            "Only whitelisted users can access. Please contact the administrator for help."
        )
    }
    
    def __init__(self, language: str = "zh", custom_templates: Dict[str, str] = None):
        """初始化消息模板
        
        Args:
            language: 语言代码 (zh/en)
            custom_templates: 自定义模板字典
        """
        self.language = language
        
        # 选择语言模板
        if language == "en":
            self.templates = self.TEMPLATES_EN.copy()
        else:
            self.templates = self.TEMPLATES_ZH.copy()
        
        # 应用自定义模板
        if custom_templates:
            self.templates.update(custom_templates)
    
    def get_pairing_request_message(self, code: str) -> str:
        """获取配对请求消息
        
        Args:
            code: 配对码
            
        Returns:
            格式化的消息
        """
        return self.templates["pairing_request"].format(code=code)
    
    def get_pairing_pending_message(self, code: str) -> str:
        """获取配对等待消息
        
        Args:
            code: 配对码
            
        Returns:
            格式化的消息
        """
        return self.templates["pairing_pending"].format(code=code)
    
    def get_approval_message(self) -> str:
        """获取批准消息
        
        Returns:
            格式化的消息
        """
        return self.templates["approval"]
    
    def get_rejection_message(self) -> str:
        """获取拒绝消息
        
        Returns:
            格式化的消息
        """
        return self.templates["rejection"]
    
    def get_closed_message(self) -> str:
        """获取关闭模式消息
        
        Returns:
            格式化的消息
        """
        return self.templates["closed"]
