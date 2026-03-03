"""
AIOS v2 文件传输模块

提供统一的文件传输接口和实现。
"""

import os
import mimetypes
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, BinaryIO
from enum import Enum
import logging


logger = logging.getLogger(__name__)


class FileType(Enum):
    """文件类型枚举"""
    IMAGE = "image"
    DOCUMENT = "document"
    AUDIO = "audio"
    VIDEO = "video"
    OTHER = "other"


# 文件大小限制（字节）
FILE_SIZE_LIMITS = {
    FileType.IMAGE: 10 * 1024 * 1024,      # 10MB
    FileType.DOCUMENT: 50 * 1024 * 1024,   # 50MB
    FileType.AUDIO: 20 * 1024 * 1024,      # 20MB
    FileType.VIDEO: 100 * 1024 * 1024,     # 100MB
    FileType.OTHER: 20 * 1024 * 1024,      # 20MB
}


# 支持的 MIME 类型
SUPPORTED_MIME_TYPES = {
    FileType.IMAGE: [
        "image/jpeg", "image/jpg", "image/png", "image/gif",
        "image/webp", "image/bmp"
    ],
    FileType.DOCUMENT: [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "text/plain", "text/csv"
    ],
    FileType.AUDIO: [
        "audio/mpeg", "audio/mp3", "audio/wav", "audio/ogg",
        "audio/m4a", "audio/aac"
    ],
    FileType.VIDEO: [
        "video/mp4", "video/mpeg", "video/quicktime", "video/x-msvideo",
        "video/webm"
    ]
}


@dataclass
class FileMessage:
    """
    文件消息数据类
    
    统一的文件消息格式，用于在适配器之间传递文件信息。
    """
    
    file_path: str
    """文件路径"""
    
    file_type: FileType
    """文件类型"""
    
    file_size: int
    """文件大小（字节）"""
    
    mime_type: str
    """MIME 类型"""
    
    file_name: Optional[str] = None
    """文件名（可选）"""
    
    caption: Optional[str] = None
    """文件说明（可选）"""
    
    thumbnail: Optional[str] = None
    """缩略图路径（可选）"""
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    """额外的元数据"""
    
    def __post_init__(self):
        """初始化后验证"""
        # 如果没有提供文件名，从路径提取
        if not self.file_name:
            self.file_name = os.path.basename(self.file_path)
        
        # 验证文件存在
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"文件不存在: {self.file_path}")
        
        # 验证文件大小
        actual_size = os.path.getsize(self.file_path)
        if actual_size != self.file_size:
            logger.warning(
                f"文件大小不匹配: 预期 {self.file_size}, 实际 {actual_size}"
            )
            self.file_size = actual_size
    
    @classmethod
    def from_path(
        cls,
        file_path: str,
        caption: Optional[str] = None,
        thumbnail: Optional[str] = None
    ) -> "FileMessage":
        """
        从文件路径创建 FileMessage
        
        Args:
            file_path: 文件路径
            caption: 文件说明
            thumbnail: 缩略图路径
            
        Returns:
            FileMessage 实例
        """
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 获取文件信息
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        # 检测 MIME 类型
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            mime_type = "application/octet-stream"
        
        # 确定文件类型
        file_type = detect_file_type(mime_type)
        
        return cls(
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            mime_type=mime_type,
            file_name=file_name,
            caption=caption,
            thumbnail=thumbnail
        )
    
    def validate(self) -> bool:
        """
        验证文件消息
        
        Returns:
            是否有效
        """
        try:
            # 检查文件存在
            if not os.path.exists(self.file_path):
                logger.error(f"文件不存在: {self.file_path}")
                return False
            
            # 检查文件大小
            max_size = FILE_SIZE_LIMITS.get(self.file_type, FILE_SIZE_LIMITS[FileType.OTHER])
            if self.file_size > max_size:
                logger.error(
                    f"文件过大: {self.file_size} > {max_size} "
                    f"({self.file_type.value})"
                )
                return False
            
            # 检查 MIME 类型
            if not is_mime_type_supported(self.mime_type, self.file_type):
                logger.error(
                    f"不支持的 MIME 类型: {self.mime_type} "
                    f"({self.file_type.value})"
                )
                return False
            
            # 检查缩略图（如果提供）
            if self.thumbnail and not os.path.exists(self.thumbnail):
                logger.warning(f"缩略图不存在: {self.thumbnail}")
                self.thumbnail = None
            
            return True
            
        except Exception as e:
            logger.error(f"验证文件消息失败: {e}", exc_info=True)
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "file_path": self.file_path,
            "file_type": self.file_type.value,
            "file_size": self.file_size,
            "mime_type": self.mime_type,
            "file_name": self.file_name,
            "caption": self.caption,
            "thumbnail": self.thumbnail,
            "metadata": self.metadata
        }


def detect_file_type(mime_type: str) -> FileType:
    """
    根据 MIME 类型检测文件类型
    
    Args:
        mime_type: MIME 类型
        
    Returns:
        文件类型
    """
    # 精确匹配
    for file_type, mime_types in SUPPORTED_MIME_TYPES.items():
        if mime_type in mime_types:
            return file_type
    
    # 根据主类型判断
    if "/" in mime_type:
        main_type = mime_type.split("/")[0]
        if main_type == "image":
            return FileType.IMAGE
        elif main_type == "audio":
            return FileType.AUDIO
        elif main_type == "video":
            return FileType.VIDEO
        elif main_type in ["application", "text"]:
            return FileType.DOCUMENT
    
    return FileType.OTHER


def is_mime_type_supported(mime_type: str, file_type: FileType) -> bool:
    """
    检查 MIME 类型是否支持
    
    Args:
        mime_type: MIME 类型
        file_type: 文件类型
        
    Returns:
        是否支持
    """
    supported = SUPPORTED_MIME_TYPES.get(file_type, [])
    
    # 精确匹配
    if mime_type in supported:
        return True
    
    # 主类型匹配
    main_type = mime_type.split("/")[0]
    for supported_mime in supported:
        if supported_mime.startswith(main_type + "/"):
            return True
    
    return False


def validate_file_size(file_size: int, file_type: FileType) -> bool:
    """
    验证文件大小
    
    Args:
        file_size: 文件大小（字节）
        file_type: 文件类型
        
    Returns:
        是否在限制内
    """
    max_size = FILE_SIZE_LIMITS.get(file_type, FILE_SIZE_LIMITS[FileType.OTHER])
    return file_size <= max_size


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化的字符串（如 "1.5 MB"）
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


class FileTransferMixin:
    """
    文件传输混入类
    
    为适配器提供文件传输功能。
    """
    
    async def upload_file(
        self,
        file_path: str,
        file_type: Optional[FileType] = None
    ) -> str:
        """
        上传文件
        
        Args:
            file_path: 文件路径
            file_type: 文件类型（可选，自动检测）
            
        Returns:
            文件 ID 或 URL
        """
        raise NotImplementedError("子类必须实现 upload_file 方法")
    
    async def download_file(
        self,
        file_id: str,
        save_path: str
    ) -> bool:
        """
        下载文件
        
        Args:
            file_id: 文件 ID 或 URL
            save_path: 保存路径
            
        Returns:
            是否成功
        """
        raise NotImplementedError("子类必须实现 download_file 方法")
    
    async def send_file_message(
        self,
        user_id: str,
        file_message: FileMessage,
        **kwargs
    ) -> bool:
        """
        发送文件消息
        
        Args:
            user_id: 用户 ID
            file_message: 文件消息
            **kwargs: 平台特定参数
            
        Returns:
            是否成功
        """
        # 验证文件消息
        if not file_message.validate():
            logger.error("文件消息验证失败")
            return False
        
        try:
            # 上传文件
            file_id = await self.upload_file(
                file_message.file_path,
                file_message.file_type
            )
            
            if not file_id:
                logger.error("文件上传失败")
                return False
            
            # 发送消息（由子类实现具体逻辑）
            return await self._send_file_with_id(
                user_id=user_id,
                file_id=file_id,
                file_message=file_message,
                **kwargs
            )
            
        except Exception as e:
            logger.error(f"发送文件消息失败: {e}", exc_info=True)
            return False
    
    async def _send_file_with_id(
        self,
        user_id: str,
        file_id: str,
        file_message: FileMessage,
        **kwargs
    ) -> bool:
        """
        使用文件 ID 发送消息（由子类实现）
        
        Args:
            user_id: 用户 ID
            file_id: 文件 ID
            file_message: 文件消息
            **kwargs: 平台特定参数
            
        Returns:
            是否成功
        """
        raise NotImplementedError("子类必须实现 _send_file_with_id 方法")

