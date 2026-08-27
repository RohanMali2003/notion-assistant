"""Unit tests for Task domain model, TaskStore protocol, and FakeTaskStore."""

from app.domain.task import Task
from app.notion_task_store import FakeTaskStore


def test_task_domain_model():
    t = Task(
        id="t1",
        title="Implement TaskStore",
        status="In progress",
        priority="High",
        due_date="2026-08-27",
    )
    assert t.title == "Implement TaskStore"
    assert t.is_in_progress is True
    assert t.is_completed is False

    t.status = "Done"
    assert t.is_completed is True
    assert t.is_in_progress is False


def test_fake_task_store_crud():
    store = FakeTaskStore()

    task1 = store.create_task(
        title="Finish report",
        status="To Do",
        priority="High",
        due_date="2026-08-28",
        tags=["work"],
    )
    assert task1.id.startswith("task_")
    assert task1.title == "Finish report"

    # Query
    fetched = store.get_task(task1.id)
    assert fetched is not None
    assert fetched.priority == "High"

    # Update status
    updated = store.update_task_status(task1.id, "Done")
    assert updated is not None
    assert updated.status == "Done"
    assert updated.is_completed is True

    # Filter by priority
    today_high = store.query_today_tasks(priority="High")
    assert len(today_high) == 1
    today_low = store.query_today_tasks(priority="Low")
    assert len(today_low) == 0

    # Archive
    archived = store.archive_task(task1.id)
    assert archived is True
    assert store.get_task(task1.id) is None
