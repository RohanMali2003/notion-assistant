from unittest.mock import MagicMock, patch
import os
import sys
import pytest

sys.path.insert(0, os.path.abspath("."))

from cron.evening_checkin import run_evening_checkin


def test_evening_checkin_missing_env_vars(monkeypatch):
    """Test that missing required environment variables raises ValueError."""
    monkeypatch.delenv("NOTION_API_KEY", raising=False)
    monkeypatch.delenv("NOTION_TOKEN", raising=False)
    monkeypatch.delenv("NOTION_TASKS_DB_ID", raising=False)
    monkeypatch.delenv("NOTION_DATABASE_ID", raising=False)
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)

    with pytest.raises(ValueError) as exc_info:
        run_evening_checkin()

    assert "Missing required environment variable(s)" in str(exc_info.value)


def test_evening_checkin_all_completed(monkeypatch):
    """Test message when all tasks for today are done."""
    monkeypatch.setenv("NOTION_API_KEY", "fake_key")
    monkeypatch.setenv("NOTION_TASKS_DB_ID", "fake_db")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "fake_bot_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "fake_chat_id")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"ok": True}

    with patch("cron.evening_checkin.NotionAssistantClient") as mock_notion_cls, \
         patch("cron.evening_checkin.requests.post", return_value=mock_response) as mock_post:

        mock_notion_inst = MagicMock()
        mock_notion_inst.get_categorized_reminder_candidates.return_value = {
            "due_today": [],
            "overdue": [],
            "due_soon": [],
            "high_priority_no_due": [],
        }
        mock_notion_cls.return_value = mock_notion_inst

        run_evening_checkin()

        mock_post.assert_called_once()
        payload = mock_post.call_args[1]["json"]
        assert "Evening Accountability Check-in" in payload["text"]
        assert "All tasks for today are completed" in payload["text"]


def test_evening_checkin_with_pending_tasks(monkeypatch):
    """Test message when today tasks and recent overdue tasks are pending."""
    monkeypatch.setenv("NOTION_API_KEY", "fake_key")
    monkeypatch.setenv("NOTION_TASKS_DB_ID", "fake_db")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "fake_bot_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "fake_chat_id")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"ok": True}

    with patch("cron.evening_checkin.NotionAssistantClient") as mock_notion_cls, \
         patch("cron.evening_checkin.requests.post", return_value=mock_response) as mock_post:

        mock_notion_inst = MagicMock()
        mock_notion_inst.get_categorized_reminder_candidates.return_value = {
            "due_today": [{"title": "LeetCode #200"}],
            "overdue": [{"title": "Send Paper Draft", "days_overdue": 1}],
            "due_soon": [],
            "high_priority_no_due": [],
        }
        mock_notion_cls.return_value = mock_notion_inst

        run_evening_checkin()

        mock_post.assert_called_once()
        payload = mock_post.call_args[1]["json"]
        assert "Pending for Today:" in payload["text"]
        assert "LeetCode #200" in payload["text"]
        assert "Recently Overdue:" in payload["text"]
        assert "Send Paper Draft (1d overdue)" in payload["text"]
