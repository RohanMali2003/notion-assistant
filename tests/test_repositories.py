"""Tests for Ocean v0 Repositories (Task, Workspace, Finance)."""

import pytest
from unittest.mock import MagicMock

from app.repositories.task_repository import NotionTaskRepository, TaskEntity
from app.repositories.workspace_repository import NotionWorkspaceRepository, WorkspaceDocument
from app.repositories.finance_repository import SQLiteFinanceRepository


def test_notion_task_repository():
    mock_client = MagicMock()
    mock_client.get_tasks_due_today.return_value = [
        {"id": "t1", "title": "Finish report", "status": "To Do", "due_date": "2026-08-29", "url": "https://notion.so/t1"}
    ]
    mock_client.add_task.return_value = {
        "id": "t2", "title": "Buy groceries", "url": "https://notion.so/t2"
    }

    repo = NotionTaskRepository(mock_client)
    
    # Get today tasks
    tasks = repo.get_today_tasks()
    assert len(tasks) == 1
    assert tasks[0].title == "Finish report"

    # Create task
    new_task = repo.create_task("Buy groceries", priority="Medium", due_date="2026-08-30")
    assert new_task.title == "Buy groceries"
    mock_client.add_task.assert_called_once()


def test_notion_workspace_repository():
    mock_client = MagicMock()
    mock_client.client = MagicMock()
    mock_client._request_with_retry.side_effect = [
        # search
        {
            "results": [
                {
                    "id": "p1",
                    "properties": {"title": {"type": "title", "title": [{"plain_text": "Distributed Systems Notes"}]}},
                    "url": "https://notion.so/p1",
                    "created_time": "2026-08-20T00:00:00Z",
                    "last_edited_time": "2026-08-29T00:00:00Z",
                }
            ]
        },
        # read_document (search to resolve)
        {
            "results": [
                {
                    "id": "p1",
                    "properties": {"title": {"type": "title", "title": [{"plain_text": "Distributed Systems Notes"}]}},
                    "url": "https://notion.so/p1",
                }
            ]
        },
        # read_document (blocks)
        {
            "results": [
                {
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"plain_text": "Raft is a consensus algorithm."}]},
                }
            ]
        },
    ]

    repo = NotionWorkspaceRepository(mock_client)

    docs = repo.search_workspace("Distributed Systems")
    assert len(docs) == 1
    assert docs[0].title == "Distributed Systems Notes"

    doc = repo.read_document("Distributed Systems Notes")
    assert "Raft is a consensus algorithm" in doc.content


def test_sqlite_finance_repository():
    repo = SQLiteFinanceRepository()

    runway = repo.calculate_runway()
    assert runway.total_liquid_capital > 0
    assert runway.monthly_burn_rate > 0
    assert runway.runway_months > 0

    bs = repo.get_balance_sheet()
    assert bs.total_assets > 0
    assert bs.net_worth > 0

    res = repo.log_expense(amount=25.50, category="Food", description="Lunch")
    assert res["status"] == "success"
    assert res["amount"] == 25.50
