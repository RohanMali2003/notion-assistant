"""Unit tests for WhatsApp interactive webhook payload handling in main.py."""

from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
import pytest
from app.main import app, _extract_whatsapp_event


def test_extract_whatsapp_event_button_reply():
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "from": "1234567890",
                                    "type": "interactive",
                                    "interactive": {
                                        "type": "button_reply",
                                        "button_reply": {
                                            "id": "btn_email",
                                            "title": "Email Draft",
                                        },
                                    },
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    event = _extract_whatsapp_event(payload)
    assert event["sender"] == "1234567890"
    assert event["type"] == "button_reply"
    assert event["button_id"] == "btn_email"
    assert event["button_title"] == "Email Draft"


def test_extract_whatsapp_event_list_reply():
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "from": "1234567890",
                                    "type": "interactive",
                                    "interactive": {
                                        "type": "list_reply",
                                        "list_reply": {
                                            "id": "cat_projects",
                                            "title": "Projects",
                                        },
                                    },
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    event = _extract_whatsapp_event(payload)
    assert event["sender"] == "1234567890"
    assert event["type"] == "list_reply"
    assert event["list_id"] == "cat_projects"


@patch("app.main.process_incoming_text_message")
def test_whatsapp_webhook_button_click(mock_process, monkeypatch):
    client = TestClient(app)
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "messages": [
                                {
                                    "from": "1234567890",
                                    "type": "interactive",
                                    "interactive": {
                                        "type": "button_reply",
                                        "button_reply": {
                                            "id": "btn_start",
                                            "title": "Start Deep Work",
                                        },
                                    },
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }
    resp = client.post("/webhook", json=payload)
    assert resp.status_code == 200
    assert resp.text == "EVENT_RECEIVED"
    mock_process.assert_called_once()
