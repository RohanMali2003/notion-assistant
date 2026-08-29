"""Tests for Rollback / Undo Service."""

import pytest
from unittest.mock import MagicMock

from app.memory import conversation_memory
from app.rollback_service import execute_rollback


def test_execute_rollback_no_mutations():
    sender = "test_rollback_user_empty"
    conversation_memory.clear(sender)

    mock_notion = MagicMock()
    mock_notion.client = MagicMock()

    res = execute_rollback(sender_id=sender, notion_client=mock_notion)
    assert res["status"] == "not_found"
    assert "No recent actions" in res["reply_text"]


def test_execute_rollback_created_task():
    sender = "test_rollback_user_created"
    conversation_memory.clear(sender)

    # Record mutation
    conversation_memory.record_mutation(
        sender_id=sender,
        action_type="CREATE_TASK",
        target_title="Tasks",
        affected_items=[{"id": "page_to_archive", "title": "Buy groceries"}],
    )

    mock_notion = MagicMock()
    mock_notion.client = MagicMock()
    mock_notion._request_with_retry = MagicMock()

    res = execute_rollback(sender_id=sender, notion_client=mock_notion)
    assert res["status"] == "ok"
    assert "Rolled Back Last Action" in res["reply_text"]
    assert "Buy groceries" in res["reply_text"]
    mock_notion._request_with_retry.assert_called_once()
