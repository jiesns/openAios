"""
测试配置

提供测试用的配置和凭证。
"""

import os

# 测试用的 Token（从环境变量读取，如果没有则使用默认值）
TEST_SLACK_BOT_TOKEN = os.getenv("TEST_SLACK_BOT_TOKEN", "xoxb-test")
TEST_SLACK_APP_TOKEN = os.getenv("TEST_SLACK_APP_TOKEN", "xapp-test")
TEST_TELEGRAM_BOT_TOKEN = os.getenv("TEST_TELEGRAM_BOT_TOKEN", "test-token")
TEST_DISCORD_BOT_TOKEN = os.getenv("TEST_DISCORD_BOT_TOKEN", "test-token")
TEST_OPENAI_API_KEY = os.getenv("TEST_OPENAI_API_KEY", "test-key")
TEST_ANTHROPIC_API_KEY = os.getenv("TEST_ANTHROPIC_API_KEY", "test-key")
