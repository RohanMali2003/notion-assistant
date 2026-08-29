"""Unit tests for Daily Mission and Multi-Turn Workflow Chaining."""

import asyncio
import pytest
from app.core.state_store import SQLiteStateStore
from app.dispatcher import handle_active_workflow_reply, handle_pending_menu_reply
from app.memory import conversation_memory
from app.schemas import TaskActionAnalysis, TaskActionType


@pytest.fixture(autouse=True)
def clean_memory(tmp_path):
    test_db = str(tmp_path / "test_ocean.db")
    conversation_memory.db_path = test_db
    conversation_memory._init_db()
    conversation_memory.clear()
    yield
    conversation_memory.clear()


def test_daily_mission_lifecycle():
    sender = "user_test_mission"
    assert conversation_memory.get_daily_mission(sender) is None

    conversation_memory.set_daily_mission(sender, "Secure research meeting with Prof. Berger")
    m = conversation_memory.get_daily_mission(sender)
    assert m is not None
    assert m["mission_text"] == "Secure research meeting with Prof. Berger"
    assert m["status"] == "active"

    conversation_memory.clear_daily_mission(sender)
    assert conversation_memory.get_daily_mission(sender) is None


def test_active_workflow_opportunity_chaining():
    sender = "user_wf_test"
    # 1. Initialize workflow
    conversation_memory.set_active_workflow(
        sender_id=sender,
        workflow_type="OPPORTUNITY_WORKFLOW",
        step="AWAITING_DRAFT_ACTION",
        state_data={"target_name": "Prof. Berger"},
    )

    class MockNotion:
        def __init__(self):
            self.client = True
            self.tasks_created = []

        def add_task(self, title):
            self.tasks_created.append(title)

    mock_notion = MockNotion()

    # 2. Advance step: tap "btn_email"
    reply_card = asyncio.run(handle_active_workflow_reply(sender, "btn_email", mock_notion))
    assert reply_card is not None
    assert reply_card.header == "Email Draft Ready"
    assert any(a.id == "btn_schedule_9am" for a in reply_card.actions)

    # 3. Complete step: tap "btn_schedule_9am"
    final_card = asyncio.run(handle_active_workflow_reply(sender, "btn_schedule_9am", mock_notion))
    assert final_card is not None
    assert final_card.header == "Workflow Completed"
    assert len(mock_notion.tasks_created) == 1
    assert "Prof. Berger" in mock_notion.tasks_created[0]

    # Workflow is now completed and cleared
    assert conversation_memory.get_active_workflow(sender) is None


def test_handle_pending_menu_reply_with_button_id():
    sender = "user_btn_menu"
    conversation_memory.set_pending_menu(sender, {
        "module": "TASK_ACTION",
        "action_analysis": {
            "action": "MARK_DONE",
            "task_target_title": "CS Homework",
        },
        "candidates": [
            {"page_id": "p1", "title": "CS Homework", "url": "http://notion/p1"},
            {"page_id": "p2", "title": "CS Project", "url": "http://notion/p2"},
        ],
    })

    class MockClientPages:
        def __init__(self):
            self.updates = []

        def update(self, page_id, **kwargs):
            self.updates.append((page_id, kwargs))

    class MockNotion:
        def __init__(self):
            self.client = type("Client", (), {"pages": MockClientPages()})()

    mock_notion = MockNotion()

    # User taps button for option 1
    res = asyncio.run(handle_pending_menu_reply(sender, "menu_choice_0", mock_notion))
    assert "Marked **[CS Homework]" in res
    assert len(mock_notion.client.pages.updates) == 1
    assert mock_notion.client.pages.updates[0][0] == "p1"
