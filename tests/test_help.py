"""Tests for @help and capabilities discovery."""

import pytest
from unittest.mock import MagicMock

from app.help_service import get_help_guide
from app.dispatcher import process_incoming_text_message


def test_get_help_guide():
    guide = get_help_guide(for_whatsapp=False)
    assert "Capabilities Guide" in guide
    assert "Task Management" in guide
    assert "Second-Brain Search" in guide
    assert "1-Tap URL & Paper Ingestion" in guide
    assert "LeetCode Solution Review" in guide
    assert "Finances & Cash Runway" in guide
    assert "Undo & Rollback" in guide


@pytest.mark.anyio
async def test_dispatcher_help_trigger():
    mock_notion = MagicMock()
    mock_notion.client = MagicMock()

    reply = await process_incoming_text_message(
        text="@help",
        sender_id="test_help_user",
        notion_client=mock_notion,
    )

    assert reply is not None
    assert "Capabilities Guide" in reply
    assert "Task Management" in reply
    assert "LeetCode Solution Review" in reply
