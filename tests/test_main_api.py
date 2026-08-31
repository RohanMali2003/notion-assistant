"""Tests for Ocean v0 FastAPI Endpoints (app/main.py)."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_debug_endpoint():
    response = client.get("/ocean/debug")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "databases" in data


def test_whatsapp_webhook_handshake_success(monkeypatch):
    monkeypatch.setenv("WHATSAPP_VERIFY_TOKEN", "my_secret_token")
    response = client.get("/webhook?hub.mode=subscribe&hub.verify_token=my_secret_token&hub.challenge=CHALLENGE_123")
    assert response.status_code == 200
    assert response.text == "CHALLENGE_123"


def test_whatsapp_webhook_handshake_failure(monkeypatch):
    monkeypatch.setenv("WHATSAPP_VERIFY_TOKEN", "my_secret_token")
    response = client.get("/webhook?hub.mode=subscribe&hub.verify_token=wrong_token&hub.challenge=CHALLENGE_123")
    assert response.status_code == 403


@patch("app.main.process_incoming_text_message", new_callable=AsyncMock)
def test_whatsapp_webhook_post_message(mock_process):
    mock_process.return_value = "Hello back!"
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "from": "15551234567",
                                    "type": "text",
                                    "text": {"body": "Hello Ocean!"},
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    response = client.post("/webhook", json=payload)
    assert response.status_code == 200
    assert response.text == "EVENT_RECEIVED"
    mock_process.assert_awaited_once()


@patch("app.main.process_incoming_text_message", new_callable=AsyncMock)
def test_telegram_webhook_post_message(mock_process, monkeypatch):
    monkeypatch.delenv("TELEGRAM_WEBHOOK_SECRET", raising=False)
    mock_process.return_value = "Hello from Ocean!"
    payload = {
        "message": {
            "text": "What tasks do I have?",
            "chat": {"id": 123456},
        }
    }
    response = client.post("/webhook/telegram", json=payload)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    mock_process.assert_awaited_once()


@patch("app.engine.conversation_engine.conversation_engine.process_message", new_callable=AsyncMock)
def test_chat_endpoint(mock_process):
    mock_process.return_value = "Here are your tasks for today."
    payload = {
        "message": "What is due today?",
        "sender_id": "test_user_42",
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Here are your tasks for today."
    assert data["sender_id"] == "test_user_42"


@patch("app.main.process_incoming_text_message", new_callable=AsyncMock)
@patch("app.whatsapp_client.WhatsAppAssistantClient.download_media_bytes")
@patch("app.ai.transcribe_audio_bytes")
def test_whatsapp_webhook_post_audio(mock_transcribe, mock_download, mock_process):
    mock_download.return_value = (b"fake_audio_data", "audio/ogg")
    mock_transcribe.return_value = "Remind me to submit CICS app tomorrow"
    mock_process.return_value = "Reminder scheduled."

    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "from": "15551234567",
                                    "type": "audio",
                                    "audio": {
                                        "id": "audio_msg_999",
                                        "mime_type": "audio/ogg",
                                    },
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    response = client.post("/webhook", json=payload)
    assert response.status_code == 200
    assert response.text == "EVENT_RECEIVED"
    mock_download.assert_called_once_with(media_id="audio_msg_999")
    mock_transcribe.assert_called_once()
    mock_process.assert_awaited_once()
    call_text = mock_process.call_args[1]["text"]
    assert "Remind me to submit CICS app tomorrow" in call_text

