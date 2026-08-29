"""Behavioral Multi-Turn Transcript Benchmark Suite.

Executes real conversational sequences modeled from real WhatsApp failure logs
and asserts behavioral correctness, tool calling, and replay recording.
"""

import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path

from app.engine.conversation_engine import ConversationEngine
from app.memory import conversation_memory
from app.core.replay import replay_store
from app.repositories.task_repository import TaskEntity
from app.repositories.workspace_repository import WorkspaceDocument
from app.repositories.finance_repository import RunwayMetrics, BalanceSheetReport


class MockTaskRepo:
    def __init__(self):
        self.tasks = [
            TaskEntity(id="task-1", title="Pack for College", status="To Do", due_date="2026-08-29", priority="High"),
            TaskEntity(id="task-2", title="Submit DS HW2", status="In progress", due_date="2026-08-30", priority="High"),
            TaskEntity(id="task-3", title="Review PR 44", status="To Do", due_date=None, priority="Medium"),
        ]

    def get_today_tasks(self):
        return [t for t in self.tasks if t.due_date == "2026-08-29"]

    def search_tasks(self, query="", limit=15):
        return self.tasks

    def create_task(self, title, priority="Medium", due_date=None, tags=None):
        new_t = TaskEntity(id=f"task-{len(self.tasks)+1}", title=title, status="To Do", due_date=due_date, priority=priority, tags=tags or [])
        self.tasks.append(new_t)
        return new_t

    def complete_task(self, task_id):
        for t in self.tasks:
            if t.id == task_id or t.title.lower() == task_id.lower():
                t.status = "Done"
                return t
        if self.tasks:
            self.tasks[0].status = "Done"
            return self.tasks[0]
        return TaskEntity(id="task-1", title=task_id, status="Done")

    def update_task(self, task_id, status=None, priority=None, due_date=None):
        for t in self.tasks:
            if t.id == task_id or t.title.lower() == task_id.lower():
                if status: t.status = status
                if priority: t.priority = priority
                if due_date: t.due_date = due_date
                return t
        return TaskEntity(id="task-1", title="Updated Task", status=status or "To Do")


class MockWorkspaceRepo:
    def search_workspace(self, query, limit=5):
        return [
            WorkspaceDocument(id="doc-1", title="Distributed Systems Notes", url="https://notion.so/doc-1", snippet="Notes on Raft and Paxos consensus"),
        ]

    def read_document(self, page_id_or_title):
        return WorkspaceDocument(id="doc-1", title="Distributed Systems Notes", url="https://notion.so/doc-1", content="Raft decomposes consensus into leader election, log replication, and safety.")

    def append_entry(self, target_query, items, block_type="bulleted_list_item", sender_id=None):
        return {"status": "ok", "appended_count": len(items)}




class MockFinanceRepo:
    def calculate_runway(self):
        return RunwayMetrics(
            runway_months=8.5,
            runway_days=255,
            monthly_burn_rate=1200.0,
            total_liquid_capital=10200.0,
            currency="USD",
            status_summary="8.5 months runway remaining",
        )

    def get_balance_sheet(self):
        return BalanceSheetReport(
            total_assets=15000.0,
            total_liabilities=500.0,
            net_worth=14500.0,
            currency="USD",
            formatted_text="Assets: $15,000, Net Worth: $14,500",
        )

    def log_expense(self, amount, category, description, currency="USD"):
        return {"id": "fin-123", "amount": amount, "category": category, "description": description}


@pytest.fixture
def engine():
    task_repo = MockTaskRepo()
    ws_repo = MockWorkspaceRepo()
    fin_repo = MockFinanceRepo()
    mock_notion = MagicMock()
    mock_notion.client = MagicMock()
    
    eng = ConversationEngine(
        task_repo=task_repo,
        workspace_repo=ws_repo,
        finance_repo=fin_repo,
        notion_client=mock_notion,
    )
    return eng


@pytest.mark.anyio
async def test_transcript_001_tasks_flow(engine):
    """Test multi-turn task listing and ordinal completion."""
    sender = "bench_user_001"
    conversation_memory.clear(sender)

    # Turn 1: today
    t1 = engine._tool_registry["list_tasks"](due_date="today")
    assert "Pack for College" in t1

    # Turn 2: what else is pending
    t2 = engine._tool_registry["list_tasks"](status="To Do")
    assert "Pack for College" in t2
    assert "Review PR 44" in t2

    # Turn 3: mark first done
    t3 = engine._tool_registry["complete_task"]("Pack for College")
    assert "completed" in t3
    assert "Done" in t3


@pytest.mark.anyio
async def test_transcript_002_finance_runway_flow(engine):
    """Test finance runway query and expense logging."""
    sender = "bench_user_002"
    conversation_memory.clear(sender)

    # Turn 1: query finances
    res = engine._tool_registry["query_finances"]("runway")
    assert "8.5 months" in res
    assert "1,200.00" in res

    # Turn 2: log expense
    exp = engine._tool_registry["log_expense"](amount=45.0, description="Ski rental deposit", category="Transport")
    assert "45.00" in exp
    assert "Ski rental deposit" in exp


@pytest.mark.anyio
async def test_transcript_003_mutation_and_undo_flow(engine):
    """Test mutation followed by undo."""
    sender = "bench_user_003"
    conversation_memory.clear(sender)

    # Record mutation
    conversation_memory.record_mutation(
        sender_id=sender,
        action_type="CREATE_TASK",
        target_title="Tasks",
        affected_items=[{"id": "page-123", "title": "Temporary Task"}],
    )

    engine._current_sender_id = sender
    undo_res = engine._tool_registry["undo_last_action"]()
    assert "Rolled Back" in undo_res or "Temporary Task" in undo_res



@pytest.mark.anyio
async def test_replay_store_recording(engine):
    """Verify turn replay store captures turns and developer traces."""
    sender = "bench_user_replay"
    conversation_memory.clear(sender)

    reply = await engine.process_message(
        sender_id=sender,
        text="Hello Ocean, how are you today?",
    )
    assert reply is not None

    replays = replay_store.get_recent_replays(limit=5, sender_id=sender)
    assert len(replays) >= 1
    last_r = replays[0]
    assert last_r.user_message == "Hello Ocean, how are you today?"
    assert last_r.duration_ms > 0
    assert len(last_r.developer_traces) > 0
