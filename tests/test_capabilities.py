"""Unit tests for Atomic Capability Tools and Registry."""

from unittest.mock import MagicMock
from app.repositories.finance_repository import FinanceRepository, RunwayMetrics, BalanceSheetReport
from app.repositories.task_repository import TaskEntity, TaskRepository
from app.repositories.workspace_repository import WorkspaceDocument, WorkspaceRepository
from app.tools.finance import calculate_runway, get_balance_sheet, log_expense
from app.tools.registry import capability_registry
from app.tools.tasks import complete_task, create_task, get_today_tasks
from app.tools.workspace import append_workspace_entry, search_workspace


def test_capability_registry_and_gemini_export():
    assert len(capability_registry._capabilities) >= 10
    groups = capability_registry.list_groups()
    assert "tasks" in groups
    assert "finance" in groups
    assert "workspace" in groups

    declarations = capability_registry.export_gemini_tool_declarations(groups=["tasks"])
    decl_names = [d["name"] for d in declarations]
    assert "create_task" in decl_names
    assert "get_today_tasks" in decl_names
    assert "complete_task" in decl_names


def test_task_capabilities():
    mock_repo = MagicMock(spec=TaskRepository)
    mock_repo.create_task.return_value = TaskEntity(
        id="task_123",
        title="Write Ocean tests",
        priority="High",
        due_date="2026-08-30",
        tags=["Engineering"],
    )
    mock_repo.get_today_tasks.return_value = [
        TaskEntity(id="task_123", title="Write Ocean tests", priority="High")
    ]
    mock_repo.complete_task.return_value = TaskEntity(
        id="task_123", title="Write Ocean tests", status="Done"
    )

    created = create_task("Write Ocean tests", priority="High", repository=mock_repo)
    assert created["id"] == "task_123"
    assert created["title"] == "Write Ocean tests"

    today_tasks = get_today_tasks(repository=mock_repo)
    assert len(today_tasks) == 1
    assert today_tasks[0]["id"] == "task_123"

    completed = complete_task("task_123", repository=mock_repo)
    assert completed["status"] == "Done"


def test_finance_capabilities():
    mock_repo = MagicMock(spec=FinanceRepository)
    mock_repo.calculate_runway.return_value = RunwayMetrics(
        total_liquid_capital=15000.0,
        monthly_burn_rate=2500.0,
        runway_months=6.0,
        runway_days=180,
        currency="USD",
        status_summary="6.0 months runway remaining.",
    )
    mock_repo.get_balance_sheet.return_value = BalanceSheetReport(
        total_assets=25000.0,
        total_liabilities=1000.0,
        net_worth=24000.0,
        currency="USD",
        formatted_text="Assets: $25,000 | Net Worth: $24,000",
    )
    mock_repo.log_expense.return_value = {"status": "success", "amount": 15.0}

    metrics = calculate_runway(repository=mock_repo)
    assert metrics["runway_months"] == 6.0

    bs = get_balance_sheet(repository=mock_repo)
    assert bs["net_worth"] == 24000.0

    logged = log_expense(15.0, "Food", "Coffee with mentor", repository=mock_repo)
    assert logged["status"] == "success"
