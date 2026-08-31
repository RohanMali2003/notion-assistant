import os
import sys
import tempfile
import time
from unittest.mock import MagicMock, patch
import pytest

sys.path.insert(0, os.path.abspath("."))

from app.core.state_store import SQLiteStateStore
from app.notifier import dispatch_due_scheduled_reminders
from app.engine.conversation_engine import ConversationEngine


@pytest.fixture
def temp_store():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    store = SQLiteStateStore(db_path=db_path)
    yield store
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except OSError:
            pass


def test_schedule_reminder_persistence(temp_store):
    res = temp_store.schedule_reminder(
        sender_id="user_1",
        reminder_text="Check cron status",
        delay_seconds=0.1,
        channel="whatsapp",
        recipient="+1234567890",
    )
    assert res["status"] == "pending"
    assert res["reminder_text"] == "Check cron status"

    # Immediately check before delay
    due = temp_store.get_due_reminders(now=time.time() - 10)
    assert len(due) == 0

    # Wait or simulate future time
    due_future = temp_store.get_due_reminders(now=time.time() + 1)
    assert len(due_future) == 1
    assert due_future[0]["id"] == res["reminder_id"]

    # Mark dispatched
    temp_store.mark_reminder_dispatched(res["reminder_id"])
    due_after_dispatch = temp_store.get_due_reminders(now=time.time() + 1)
    assert len(due_after_dispatch) == 0


def test_cancel_scheduled_reminders(temp_store):
    temp_store.schedule_reminder("user_2", "Task A", 100)
    temp_store.schedule_reminder("user_2", "Task B", 200)
    count = temp_store.cancel_scheduled_reminders("user_2")
    assert count == 2

    due = temp_store.get_due_reminders(now=time.time() + 300)
    assert len(due) == 0


def test_dispatch_due_scheduled_reminders(temp_store):
    temp_store.schedule_reminder(
        sender_id="user_3",
        reminder_text="Take vitamins",
        delay_seconds=0.0,
        recipient="+1999888777",
    )

    with patch("app.notifier.send_notification") as mock_send:
        mock_send.return_value = {"whatsapp": "success"}
        dispatched = dispatch_due_scheduled_reminders(state_store=temp_store)
        assert dispatched == 1
        mock_send.assert_called_once()
        call_kwargs = mock_send.call_args[1]
        assert "Take vitamins" in call_kwargs["text"]
        assert call_kwargs["to_phone"] == "+1999888777"


def test_conversation_engine_schedule_reminder_tool():
    engine = ConversationEngine()
    tool_fn = engine._tool_registry.get("schedule_reminder")
    assert tool_fn is not None

    with patch("app.memory.conversation_memory.schedule_reminder") as mock_sched:
        mock_sched.return_value = {"reminder_id": "rem_12345"}
        res = tool_fn("Review paper in an hour", delay_minutes=60)
        assert "Reminder scheduled successfully in 1.0 hour(s)" in res
        assert "rem_12345" in res
        mock_sched.assert_called_once()
