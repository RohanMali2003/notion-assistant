"""Tests for Ocean v0 ConversationEngine & Conversational RAG Architecture."""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from fastapi.testclient import TestClient

from app.engine.conversation_engine import ConversationEngine, OCEAN_SYSTEM_INSTRUCTION
from app.core.event_bus import EventBus, DomainEvent
from app.repositories.task_repository import TaskEntity, TaskRepository
from app.repositories.workspace_repository import WorkspaceDocument, WorkspaceRepository
from app.repositories.finance_repository import RunwayMetrics, BalanceSheetReport, FinanceRepository
from app.memory import conversation_memory


class MockTaskRepo(TaskRepository):
    def __init__(self):
        self.tasks = [
            TaskEntity(id="task-1", title="Finish OS Assignment", status="To Do", priority="High", due_date="2026-08-29"),
            TaskEntity(id="task-2", title="Buy groceries", status="Done", priority="Low", due_date="2026-08-28"),
        ]

    def create_task(self, title, priority="Medium", due_date=None, tags=None):
        t = TaskEntity(id=f"task-{len(self.tasks)+1}", title=title, priority=priority, due_date=due_date, tags=tags or [])
        self.tasks.append(t)
        return t

    def get_today_tasks(self):
        return [t for t in self.tasks if t.status != "Done"]

    def search_tasks(self, query="", limit=10):
        return self.tasks[:limit]

    def complete_task(self, task_id_or_title):
        for t in self.tasks:
            if t.id == task_id_or_title or t.title.lower() == task_id_or_title.lower():
                t.status = "Done"
                return t
        t = TaskEntity(id="task-comp", title=task_id_or_title, status="Done")
        self.tasks.append(t)
        return t

    def update_task(self, task_id, title=None, status=None, priority=None, due_date=None, tags=None):
        for t in self.tasks:
            if t.id == task_id or t.title.lower() == task_id.lower():
                if status: t.status = status
                if priority: t.priority = priority
                if due_date: t.due_date = due_date
                return t
        t = TaskEntity(id=task_id, title="Updated Task", status=status or "To Do", priority=priority or "Medium", due_date=due_date)
        return t

    def delete_task(self, task_id_or_title):
        return True


class MockWorkspaceRepo(WorkspaceRepository):
    def __init__(self):
        self.docs = [
            WorkspaceDocument(id="doc-1", title="UMass Fall 26 Plan", url="https://notion.so/umass", snippet="Course schedule and advisor notes", content="1. Take Distributed Systems\n2. Research under Prof. Berger"),
            WorkspaceDocument(id="doc-2", title="Distributed Systems Notes", url="https://notion.so/dist-sys", snippet="Raft and Paxos consensus notes", content="Paxos guarantees consensus on a distributed state machine with 2F+1 replicas."),
        ]
        self.appended = []

    def search_workspace(self, query, limit=5):
        q = query.lower()
        return [d for d in self.docs if q in d.title.lower() or q in (d.snippet or "").lower()][:limit]

    def read_document(self, page_id_or_title):
        q = page_id_or_title.lower()
        for d in self.docs:
            if d.id == page_id_or_title or q in d.title.lower():
                return d
        return WorkspaceDocument(id="doc-gen", title=page_id_or_title, url="https://notion.so/gen", content="Generic content")

    def append_entry(self, target_query, items, block_type="bulleted_list_item"):
        self.appended.append({"target": target_query, "items": items})
        return {"status": "ok", "target": target_query, "count": len(items)}


class MockFinanceRepo(FinanceRepository):
    def __init__(self):
        self.entries = []

    def log_expense(self, amount, category="General", description="", currency="USD", source_account="Checking", destination=None):
        entry = {
            "id": f"fin-{len(self.entries)+1}",
            "amount": amount,
            "description": description,
            "category": category,
            "currency": currency,
            "timestamp": "2026-08-29T12:00:00Z",
        }
        self.entries.append(entry)
        return entry

    def calculate_runway(self):
        return RunwayMetrics(
            total_liquid_capital=17400.0,
            monthly_burn_rate=1200.0,
            runway_months=14.5,
            runway_days=435,
            currency="USD",
            status_summary="14.5 months runway remaining",
        )

    def get_balance_sheet(self):
        return BalanceSheetReport(
            total_assets=25000.0,
            total_liabilities=5000.0,
            net_worth=20000.0,
            currency="USD",
            formatted_text="Assets: $25,000 | Liabilities: $5,000 | Net Worth: $20,000",
        )

    def query_ledger(self, query):
        return {"entries": self.entries}


@pytest.fixture
def mock_engine():
    task_repo = MockTaskRepo()
    ws_repo = MockWorkspaceRepo()
    fin_repo = MockFinanceRepo()
    engine = ConversationEngine(
        task_repo=task_repo,
        workspace_repo=ws_repo,
        finance_repo=fin_repo,
    )
    return engine, task_repo, ws_repo, fin_repo


def test_tool_registry_initialization(mock_engine):
    engine, _, _, _ = mock_engine
    tools = engine._tool_registry
    assert "search_workspace" in tools
    assert "read_page" in tools
    assert "list_tasks" in tools
    assert "create_task" in tools
    assert "complete_task" in tools
    assert "update_task" in tools
    assert "create_note" in tools
    assert "log_expense" in tools
    assert "query_finances" in tools


def test_search_workspace_tool(mock_engine):
    engine, _, ws_repo, _ = mock_engine
    result = engine._execute_tool("search_workspace", {"query": "Distributed"})
    assert "Distributed Systems Notes" in result
    assert "https://notion.so/dist-sys" in result


def test_read_page_tool(mock_engine):
    engine, _, ws_repo, _ = mock_engine
    result = engine._execute_tool("read_page", {"page_id_or_title": "UMass Fall 26 Plan"})
    assert "Take Distributed Systems" in result
    assert "Prof. Berger" in result


def test_task_tools_and_events(mock_engine):
    engine, task_repo, _, _ = mock_engine
    
    # 1. Create task
    create_res = engine._execute_tool("create_task", {
        "title": "Email Professor Berger",
        "priority": "High",
        "due_date": "2026-09-01",
    })
    assert "Email Professor Berger" in create_res
    assert "High" in create_res

    # 2. List tasks
    list_res = engine._execute_tool("list_tasks", {})
    assert "Email Professor Berger" in list_res

    # 3. Complete task
    comp_res = engine._execute_tool("complete_task", {"task_id_or_title": "Email Professor Berger"})
    assert "Done" in comp_res


def test_create_note_tool(mock_engine):
    engine, _, ws_repo, _ = mock_engine
    res = engine._execute_tool("create_note", {
        "title": "Great meeting with Sarah",
        "content": "Discussed distributed caching architectures.",
        "target_document": "Daily Logs",
    })
    assert "Daily Logs" in res
    assert len(ws_repo.appended) == 1


def test_finance_tools(mock_engine):
    engine, _, _, fin_repo = mock_engine
    
    # Log expense
    res = engine._execute_tool("log_expense", {
        "amount": 42.50,
        "description": "Lunch with team",
        "category": "Food",
    })
    assert "42.50" in res
    assert "Lunch with team" in res
    assert len(fin_repo.entries) == 1

    # Query runway
    runway_res = engine._execute_tool("query_finances", {"query_type": "runway"})
    assert "14.5 months" in runway_res


@pytest.mark.anyio
async def test_conversational_chat_flow():
    """Test conversation flow without tool invocation (pure talk like Gemini)."""
    from app.engine.conversation_engine import ConversationEngine

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.function_calls = None
    mock_response.text = "I understand you're feeling anxious about internships. It's completely normal at this stage. Let's break down your target companies and resume polish into small steps."
    mock_client.models.generate_content.return_value = mock_response

    engine = ConversationEngine()

    with patch("app.engine.conversation_engine.get_gemini_client", return_value=mock_client):
        sender_id = "test_user_chat"
        reply = await engine.process_message(
            sender_id=sender_id,
            text="I'm worried about internships and getting interviews.",
        )

        assert "internships" in reply.lower()
        history = conversation_memory.get_history(sender_id)
        assert len(history) >= 2


@pytest.mark.anyio
async def test_tool_calling_loop():
    """Test Gemini invoking a tool and receiving grounded answer."""
    from app.engine.conversation_engine import ConversationEngine

    mock_client = MagicMock()
    
    # First response triggers tool call
    mock_call = MagicMock()
    mock_call.name = "list_tasks"
    mock_call.args = {"due_date": "today"}
    
    mock_resp_1 = MagicMock()
    mock_resp_1.function_calls = [mock_call]
    mock_resp_1.text = None

    # Second response gives final synthesized answer
    mock_resp_2 = MagicMock()
    mock_resp_2.function_calls = None
    mock_resp_2.text = "You have 1 active task for today: **Finish OS Assignment** [High Priority]."

    mock_client.models.generate_content.side_effect = [mock_resp_1, mock_resp_2]

    task_repo = MockTaskRepo()
    engine = ConversationEngine(task_repo=task_repo)

    with patch("app.engine.conversation_engine.get_gemini_client", return_value=mock_client):
        sender_id = "test_user_tools"
        reply = await engine.process_message(
            sender_id=sender_id,
            text="What tasks do I have due today?",
        )

        assert "Finish OS Assignment" in reply
        assert mock_client.models.generate_content.call_count == 2


@pytest.mark.anyio
async def test_rest_chat_endpoint():
    """Test POST /chat FastAPI endpoint."""
    from app.main import app

    client = TestClient(app)
    with patch("app.engine.conversation_engine.conversation_engine.process_message", new_callable=AsyncMock) as mock_proc:
        mock_proc.return_value = "Hello! I am Ocean, your second brain."
        
        response = client.post("/chat", json={"message": "Hey Ocean", "sender_id": "rest_tester"})
        assert response.status_code == 200
        data = response.json()
        assert data["reply"] == "Hello! I am Ocean, your second brain."
        assert data["sender_id"] == "rest_tester"


@pytest.mark.anyio
async def test_multiturn_conversational_continuity():
    """Test conversational context retention across turns."""
    from app.engine.conversation_engine import ConversationEngine

    mock_client = MagicMock()
    
    # Turn 1: User says they had a meeting
    mock_resp_1 = MagicMock()
    mock_resp_1.function_calls = None
    mock_resp_1.text = "That sounds like a great sync with Prof. Berger! Do you want to note down any action items?"

    # Turn 2: User says "Yes, add a task to send him the draft paper by Friday"
    mock_call = MagicMock()
    mock_call.name = "create_task"
    mock_call.args = {"title": "Send draft paper to Prof. Berger", "due_date": "2026-09-04", "priority": "High"}
    
    mock_resp_2a = MagicMock()
    mock_resp_2a.function_calls = [mock_call]
    mock_resp_2a.text = None

    mock_resp_2b = MagicMock()
    mock_resp_2b.function_calls = None
    mock_resp_2b.text = "I've added the task **Send draft paper to Prof. Berger** [High Priority, Due: 2026-09-04] to your Notion."

    mock_client.models.generate_content.side_effect = [mock_resp_1, mock_resp_2a, mock_resp_2b]

    task_repo = MockTaskRepo()
    engine = ConversationEngine(task_repo=task_repo)

    with patch("app.engine.conversation_engine.get_gemini_client", return_value=mock_client):
        sender_id = "test_multiturn_user"
        
        # Turn 1
        reply_1 = await engine.process_message(
            sender_id=sender_id,
            text="I just had a great sync with Prof. Berger about our distributed systems research.",
        )
        assert "Berger" in reply_1

        # Turn 2
        reply_2 = await engine.process_message(
            sender_id=sender_id,
            text="Yes, add a task to send him the draft paper by Friday with High priority.",
        )
        assert "Send draft paper" in reply_2
        assert len(task_repo.tasks) == 3


@pytest.mark.anyio
async def test_telegram_webhook_dispatching():
    """Test Telegram webhook dispatching message through ConversationEngine."""
    import os
    from app.main import app
    from app.config import settings

    client = TestClient(app)
    with patch("app.engine.conversation_engine.conversation_engine.process_message", new_callable=AsyncMock) as mock_proc:
        mock_proc.return_value = "Tasks listed."
        
        secret = os.getenv("TELEGRAM_WEBHOOK_SECRET") or os.getenv("WEBHOOK_SECRET") or getattr(settings, "WEBHOOK_SECRET", "")
        headers = {"X-Telegram-Bot-Api-Secret-Token": secret} if secret else {}

        payload = {
            "update_id": 99999,
            "message": {
                "message_id": 1,
                "chat": {"id": 12345678},
                "text": "What are my tasks for today?",
            }
        }
        response = client.post("/webhook/telegram", json=payload, headers=headers)
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
