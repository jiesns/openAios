"""
测试 Slack 文件传输功能
"""

import pytest
import asyncio
import tempfile
import os
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

# 添加 src 到路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aios.adapters.slack_adapter import SlackAdapter
from aios.adapters.file_transfer import FileMessage, FileType


# ============================================================================
# 测试 Slack 文件上传
# ============================================================================

@pytest.mark.asyncio
async def test_slack_upload_file():
    """测试 Slack 文件上传"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟上传响应
    adapter.client.files_upload_v2 = AsyncMock(return_value={
        "ok": True,
        "file": {"id": "F123456"}
    })
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"test content")
        temp_path = f.name
    
    try:
        # 上传文件
        file_id = await adapter.upload_file(temp_path)
        
        assert file_id == "F123456"
        adapter.client.files_upload_v2.assert_called_once()
        
        print("✅ Slack 文件上传测试通过")
        
    finally:
        os.unlink(temp_path)


@pytest.mark.asyncio
async def test_slack_upload_file_error():
    """测试 Slack 文件上传错误"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟上传失败
    adapter.client.files_upload_v2 = AsyncMock(return_value={
        "ok": False,
        "error": "upload_failed"
    })
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"test content")
        temp_path = f.name
    
    try:
        # 上传文件应该抛出异常
        with pytest.raises(RuntimeError):
            await adapter.upload_file(temp_path)
        
        print("✅ Slack 文件上传错误测试通过")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 测试 Slack 文件下载
# ============================================================================

@pytest.mark.asyncio
async def test_slack_download_file():
    """测试 Slack 文件下载"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟文件信息响应
    adapter.client.files_info = AsyncMock(return_value={
        "ok": True,
        "file": {
            "id": "F123456",
            "url_private": "https://files.slack.com/test.txt"
        }
    })
    
    # 创建临时保存路径
    with tempfile.NamedTemporaryFile(delete=False) as f:
        save_path = f.name
    
    try:
        # Mock aiohttp
        with patch("aiohttp.ClientSession") as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.read = AsyncMock(return_value=b"downloaded content")
            
            mock_get = AsyncMock()
            mock_get.__aenter__ = AsyncMock(return_value=mock_response)
            mock_get.__aexit__ = AsyncMock()
            
            mock_session_instance = AsyncMock()
            mock_session_instance.get = Mock(return_value=mock_get)
            mock_session_instance.__aenter__ = AsyncMock(return_value=mock_session_instance)
            mock_session_instance.__aexit__ = AsyncMock()
            
            mock_session.return_value = mock_session_instance
            
            # 下载文件
            result = await adapter.download_file("F123456", save_path)
            
            assert result is True
            assert os.path.exists(save_path)
            
            # 验证内容
            with open(save_path, "rb") as f:
                content = f.read()
                assert content == b"downloaded content"
            
            print("✅ Slack 文件下载测试通过")
        
    finally:
        if os.path.exists(save_path):
            os.unlink(save_path)


# ============================================================================
# 测试 Slack 发送文件消息
# ============================================================================

@pytest.mark.asyncio
async def test_slack_send_file_message():
    """测试 Slack 发送文件消息"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟上传和发送响应
    adapter.client.files_upload_v2 = AsyncMock(return_value={
        "ok": True,
        "file": {"id": "F123456"}
    })
    
    adapter.client.files_sharedPublicURL = AsyncMock(return_value={
        "ok": True
    })
    
    # 创建临时文件
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        f.write(b"fake image data")
        temp_path = f.name
    
    try:
        # 创建文件消息
        file_msg = FileMessage.from_path(temp_path, caption="测试图片")
        
        # 发送文件消息
        result = await adapter.send_file_message(
            user_id="U123456",
            file_message=file_msg,
            channel_id="C123456"
        )
        
        assert result is True
        
        # 验证调用
        assert adapter.client.files_upload_v2.call_count >= 1
        
        print("✅ Slack 发送文件消息测试通过")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 测试 Slack 发送图片
# ============================================================================

@pytest.mark.asyncio
async def test_slack_send_image():
    """测试 Slack 发送图片"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟响应
    adapter.client.files_upload_v2 = AsyncMock(return_value={
        "ok": True,
        "file": {"id": "F123456"}
    })
    
    adapter.client.files_sharedPublicURL = AsyncMock(return_value={
        "ok": True
    })
    
    # 创建临时图片文件
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(b"fake png data")
        temp_path = f.name
    
    try:
        # 发送图片
        result = await adapter.send_image(
            user_id="U123456",
            image_path=temp_path,
            caption="测试图片",
            channel_id="C123456"
        )
        
        assert result is True
        
        print("✅ Slack 发送图片测试通过")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 测试 Slack 发送文档
# ============================================================================

@pytest.mark.asyncio
async def test_slack_send_document():
    """测试 Slack 发送文档"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    # 模拟客户端
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 模拟响应
    adapter.client.files_upload_v2 = AsyncMock(return_value={
        "ok": True,
        "file": {"id": "F123456"}
    })
    
    adapter.client.files_sharedPublicURL = AsyncMock(return_value={
        "ok": True
    })
    
    # 创建临时文档文件
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(b"fake pdf data")
        temp_path = f.name
    
    try:
        # 发送文档
        result = await adapter.send_document(
            user_id="U123456",
            document_path=temp_path,
            caption="测试文档",
            channel_id="C123456"
        )
        
        assert result is True
        
        print("✅ Slack 发送文档测试通过")
        
    finally:
        os.unlink(temp_path)


# ============================================================================
# 测试错误处理
# ============================================================================

@pytest.mark.asyncio
async def test_slack_send_image_wrong_type():
    """测试发送错误类型的图片"""
    callback = AsyncMock()
    adapter = SlackAdapter(
        bot_token="xoxb-test",
        app_token="xapp-test",
        agent_callback=callback
    )
    
    adapter.client = AsyncMock()
    adapter._running = True
    
    # 创建临时文本文件（不是图片）
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"not an image")
        temp_path = f.name
    
    try:
        # 尝试作为图片发送应该失败
        result = await adapter.send_image(
            user_id="U123456",
            image_path=temp_path
        )
        
        assert result is False
        
        print("✅ Slack 发送错误类型图片测试通过")
        
    finally:
        os.unlink(temp_path)


def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("测试 Slack 文件传输功能")
    print("="*60 + "\n")
    
    # 运行测试
    asyncio.run(test_slack_upload_file())
    asyncio.run(test_slack_upload_file_error())
    asyncio.run(test_slack_download_file())
    asyncio.run(test_slack_send_file_message())
    asyncio.run(test_slack_send_image())
    asyncio.run(test_slack_send_document())
    asyncio.run(test_slack_send_image_wrong_type())
    
    print("\n" + "="*60)
    print("🎉 所有 Slack 文件传输测试通过！")
    print("="*60)


if __name__ == "__main__":
    main()
