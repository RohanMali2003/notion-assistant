"""Unit tests for Notion Cleanup & Review Cron Script (cron/notion_cleanup_review.py)."""

from unittest.mock import MagicMock, patch
import pytest

from cron.notion_cleanup_review import build_cleanup_review_message, run_notion_cleanup_review


def test_build_cleanup_review_message_with_overdue():
    mock_notion = MagicMock()
    mock_notion.get_categorized_reminder_candidates.return_value = {
        "overdue": [
            {"title": "Berkshire Dining Onboarding", "days_overdue": 17},
            {"title": "Populate Website", "days_overdue": 17},
        ],
        "high_priority_no_due": [
            {"title": "Ask GOATmini to make Ocean smarter"},
        ],
        "due_today": [],
        "due_soon": [],
    }

    res = build_cleanup_review_message(mock_notion)
    assert res["overdue_count"] == 2
    assert res["backlog_count"] == 1
    assert "🧹 *Notion Workspace Cleanup & Triage*" in res["text"]
    assert "Berkshire Dining Onboarding" in res["text"]
    assert "(17d overdue)" in res["text"]
    assert "Ask GOATmini to make Ocean smarter" in res["text"]


def test_build_cleanup_review_message_clean_workspace():
    mock_notion = MagicMock()
    mock_notion.get_categorized_reminder_candidates.return_value = {
        "overdue": [],
        "high_priority_no_due": [],
        "due_today": [],
        "due_soon": [],
    }

    res = build_cleanup_review_message(mock_notion)
    assert res["overdue_count"] == 0
    assert "✨ *Zero overdue tasks!*" in res["text"]


@patch("requests.post")
def test_run_notion_cleanup_review_telegram_success(mock_post, monkeypatch):
    monkeypatch.setenv("NOTION_API_KEY", "fake_notion_key")
    monkeypatch.setenv("NOTION_TASKS_DB_ID", "fake_db_id")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "fake_tg_token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123456")
    monkeypatch.delenv("WHATSAPP_TOKEN", raising=False)

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"ok": True}
    mock_post.return_value = mock_resp

    with patch("cron.notion_cleanup_review.NotionAssistantClient") as mock_client_cls:
        mock_instance = MagicMock()
        mock_instance.get_categorized_reminder_candidates.return_value = {
            "overdue": [{"title": "Old Task", "days_overdue": 5}],
            "high_priority_no_due": [],
            "due_today": [],
            "due_soon": [],
        }
        mock_client_cls.return_value = mock_instance

        run_notion_cleanup_review()
        mock_post.assert_called_once()
        call_kwargs = mock_post.call_args[1]
        assert "Old Task" in call_kwargs["json"]["text"]
