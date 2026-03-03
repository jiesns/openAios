"""
测试文件传输模块
"""

import pytest
import tempfile
import os
from pathlib import Path

# 添加 src 到路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.adapters.file_transfer import (
    FileMessage,
    FileType,
    detect_file_type,
    is_mime_type_supported,
    validate_file_size,
    format_file_size,
    FILE_SIZE_LIMITS
)


# ============================================================================
# 测试 FileType 和辅助函数
# ============================================================================

def test_detect_file_type():
    """测试文件类型检测"""
    assert detect_file_type("image/jpeg") == FileType.IMAGE
    assert detect_file_type("image/png") == FileType.IMAGE
    assert detect_file_type("application/pdf") == FileType.DOCUMENT
    assert detect_file_type("audio/mpeg") == FileType.AUDIO
    assert detect_file_type("video/mp4") == FileType.VIDEO
    assert detect_file_type("application/octet-stream") == FileType.DOCUMENT  # application 类型
    assert detect_file_type("unknown/type") == FileType.OTHER  # 未知类型
    
    print("✅ 文件类型检测测试通过")


def test_is_mime_type_supported():
    """测试 MIME 类型支持检查"""
    assert is_mime_type_supported("image/jpeg", FileType.IMAGE)
    assert is_mime_type_supported("image/png", FileType.IMAGE)
    assert is_mime_type_supported("application/pdf", FileType.DOCUMENT)
    assert not is_mime_type_supported("image/jpeg", FileType.AUDIO)
    
    print("✅ MIME 类型支持检查测试通过")


def test_validate_file_size():
    """测试文件大小验证"""
    # 图片限制 10MB
    assert validate_file_size(5 * 1024 * 1024, FileType.IMAGE)
    assert not validate_file_size(15 * 1024 * 1024, FileType.IMAGE)
    
    # 文档限制 50MB
    assert validate_file_size(30 * 1024 * 1024, FileType.DOCUMENT)
    assert not validate_file_size(60 * 1024 * 1024, FileType.DOCUMENT)
    
    print("✅ 文件大小验证测试通过")


def test_format_file_size():
    """测试文件大小格式化"""
    assert format_file_size(500) == "500.0 B"
    assert format_file_size(1024) == "1.0 KB"
    assert format_file_size(1024 * 1024) == "1.0 MB"
    assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"
    
    print("✅ 文件大小格式化测试通过")


# ============================================================================
# 测试 FileMessage
# ============================================================================

def test_file_message_from_path():
    """测试从路径创建 FileMessage"""
    # 创建临时文件
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"Test content")
        temp_path = f.name
    
    try:
        # 创建 FileMessage
        file_msg = FileMessage.from_path(temp_path, caption="测试文件")
        
        assert file_msg.file_path == temp_path
        assert file_msg.file_type == FileType.DOCUMENT
        assert file_msg.file_size > 0
        assert file_msg.mime_type == "text/plain"
        assert file_msg.caption == "测试文件"
        assert file_msg.file_name == os.path.basename(temp_path)
        
        print("✅ 从路径创建 FileMessage 测试通过")
        
    finally:
        os.unlink(temp_path)


def test_file_message_validation():
    """测试 FileMessage 验证"""
    # 创建临时图片文件
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        # 写入少量数据（模拟小图片）
        f.write(b"fake image data" * 100)
        temp_path = f.name
    
    try:
        # 创建有效的 FileMessage
        file_msg = FileMessage.from_path(temp_path)
        assert file_msg.validate()
        
        # 测试文件大小超限
        file_msg.file_size = 20 * 1024 * 1024  # 20MB（超过图片限制）
        assert not file_msg.validate()
        
        print("✅ FileMessage 验证测试通过")
        
    finally:
        os.unlink(temp_path)


def test_file_message_to_dict():
    """测试 FileMessage 转字典"""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(b"fake pdf")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path, caption="测试 PDF")
        data = file_msg.to_dict()
        
        assert data["file_path"] == temp_path
        assert data["file_type"] == FileType.DOCUMENT.value
        assert data["caption"] == "测试 PDF"
        assert "file_size" in data
        assert "mime_type" in data
        
        print("✅ FileMessage 转字典测试通过")
        
    finally:
        os.unlink(temp_path)


def test_file_message_with_thumbnail():
    """测试带缩略图的 FileMessage"""
    # 创建主文件和缩略图
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        f.write(b"fake video")
        video_path = f.name
    
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        f.write(b"fake thumbnail")
        thumb_path = f.name
    
    try:
        file_msg = FileMessage.from_path(
            video_path,
            caption="测试视频",
            thumbnail=thumb_path
        )
        
        assert file_msg.file_type == FileType.VIDEO
        assert file_msg.thumbnail == thumb_path
        assert file_msg.validate()
        
        print("✅ 带缩略图的 FileMessage 测试通过")
        
    finally:
        os.unlink(video_path)
        os.unlink(thumb_path)


def test_file_message_nonexistent_file():
    """测试不存在的文件"""
    with pytest.raises(FileNotFoundError):
        FileMessage.from_path("/nonexistent/file.txt")
    
    print("✅ 不存在文件测试通过")


def test_file_message_metadata():
    """测试 FileMessage 元数据"""
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"test")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path)
        file_msg.metadata["custom_key"] = "custom_value"
        file_msg.metadata["upload_time"] = "2026-02-27"
        
        data = file_msg.to_dict()
        assert data["metadata"]["custom_key"] == "custom_value"
        assert data["metadata"]["upload_time"] == "2026-02-27"
        
        print("✅ FileMessage 元数据测试通过")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 测试不同文件类型
# ============================================================================

def test_image_file_message():
    """测试图片文件消息"""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"fake png data")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path)
        assert file_msg.file_type == FileType.IMAGE
        assert file_msg.mime_type == "image/png"
        assert file_msg.validate()
        
        print("✅ 图片文件消息测试通过")
        
    finally:
        os.unlink(temp_path)


def test_document_file_message():
    """测试文档文件消息"""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(b"fake pdf data")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path)
        assert file_msg.file_type == FileType.DOCUMENT
        assert file_msg.mime_type == "application/pdf"
        assert file_msg.validate()
        
        print("✅ 文档文件消息测试通过")
        
    finally:
        os.unlink(temp_path)


def test_audio_file_message():
    """测试音频文件消息"""
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(b"fake mp3 data")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path)
        assert file_msg.file_type == FileType.AUDIO
        assert file_msg.mime_type == "audio/mpeg"
        assert file_msg.validate()
        
        print("✅ 音频文件消息测试通过")
        
    finally:
        os.unlink(temp_path)


def test_video_file_message():
    """测试视频文件消息"""
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
        f.write(b"fake mp4 data")
        temp_path = f.name
    
    try:
        file_msg = FileMessage.from_path(temp_path)
        assert file_msg.file_type == FileType.VIDEO
        assert file_msg.mime_type == "video/mp4"
        assert file_msg.validate()
        
        print("✅ 视频文件消息测试通过")
        
    finally:
        os.unlink(temp_path)


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("测试文件传输模块")
    print("="*60 + "\n")
    
    # 运行测试
    test_detect_file_type()
    test_is_mime_type_supported()
    test_validate_file_size()
    test_format_file_size()
    
    test_file_message_from_path()
    test_file_message_validation()
    test_file_message_to_dict()
    test_file_message_with_thumbnail()
    test_file_message_nonexistent_file()
    test_file_message_metadata()
    
    test_image_file_message()
    test_document_file_message()
    test_audio_file_message()
    test_video_file_message()
    
    print("\n" + "="*60)
    print("🎉 所有文件传输测试通过！")
    print("="*60)


if __name__ == "__main__":
    main()
