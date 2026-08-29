"""Tests for Telegram Assistant Client."""

import pytest
from unittest.mock import patch, MagicMock
from app.telegram_client import TelegramAssistantClient


@patch("httpx.Client.post")
def test_telegram_send_message(mock_post, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test_bot_token")
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"ok": True, "result": {}}

    client = TelegramAssistantClient(bot_token="test_bot_token")
    res = client.send_message(text="Hello Telegram!", chat_id="123456")
    
    assert res.get("ok") is True
    mock_post.assert_called_once()
