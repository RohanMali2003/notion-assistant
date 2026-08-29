"""Atomic task capabilities adhering strictly to the pure tool contract:
Input -> Validation -> Mutation -> Domain Event -> Result.
"""

from typing import Any, Dict, List, Optional

from app.core.event_bus import DomainEvent
from app.repositories.task_repository import NotionTaskRepository, TaskEntity, TaskRepository
from app.tools.registry import capability_registry


def _get_default_task_repo() -> TaskRepository:
    from app.notion_client import NotionAssistantClient
    client = NotionAssistantClient()
    return NotionTaskRepository(client)


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="create_task",
    group="tasks",
    description="Create a new task with title, priority (High/Medium/Low), optional due date (YYYY-MM-DD), and optional tags.",
)
def create_task(
    title: str,
    priority: str = "Medium",
    due_date: Optional[str] = None,
    tags: Optional[List[str]] = None,
    repository: Optional[TaskRepository] = None,
) -> Dict[str, Any]:
    """Create a new task and publish TASK_CREATED event."""
    if not title or not title.strip():
        raise ValueError("Task title cannot be empty.")

    clean_title = title.strip()
    clean_priority = priority.capitalize() if priority else "Medium"
    repo = repository or _get_default_task_repo()

    task_entity = repo.create_task(
        title=clean_title,
        priority=clean_priority,
        due_date=due_date,
        tags=tags,
    )

    # Emit Domain Event
    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="TASK_CREATED",
                aggregate_id=task_entity.id,
                aggregate_type="task",
                payload={
                    "task_id": task_entity.id,
                    "title": task_entity.title,
                    "priority": task_entity.priority,
                    "due_date": task_entity.due_date,
                    "tags": task_entity.tags,
                    "url": task_entity.url,
                },
            )
        )

    return task_entity.model_dump()


@capability_registry.register(
    name="get_today_tasks",
    group="tasks",
    description="Fetch all active tasks scheduled or due for today.",
)
def get_today_tasks(
    repository: Optional[TaskRepository] = None,
) -> List[Dict[str, Any]]:
    """Retrieve today's active tasks."""
    repo = repository or _get_default_task_repo()
    tasks = repo.get_today_tasks()
    return [t.model_dump() for t in tasks]


@capability_registry.register(
    name="complete_task",
    group="tasks",
    description="Mark a task as completed/done by task ID or title.",
)
def complete_task(
    task_id_or_title: str,
    repository: Optional[TaskRepository] = None,
) -> Dict[str, Any]:
    """Mark a task as completed and publish TASK_COMPLETED event."""
    if not task_id_or_title or not task_id_or_title.strip():
        raise ValueError("Task ID or title must be provided to complete.")

    repo = repository or _get_default_task_repo()
    task_entity = repo.complete_task(task_id_or_title.strip())

    # Emit Domain Event
    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="TASK_COMPLETED",
                aggregate_id=task_entity.id,
                aggregate_type="task",
                payload={
                    "task_id": task_entity.id,
                    "title": task_entity.title,
                    "status": "Done",
                },
            )
        )

    return task_entity.model_dump()


@capability_registry.register(
    name="update_task",
    group="tasks",
    description="Update task properties (status, priority, due date, tags) by task ID.",
)
def update_task(
    task_id: str,
    title: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str] = None,
    tags: Optional[List[str]] = None,
    repository: Optional[TaskRepository] = None,
) -> Dict[str, Any]:
    """Update task properties."""
    if not task_id:
        raise ValueError("task_id is required.")

    repo = repository or _get_default_task_repo()
    task_entity = repo.update_task(
        task_id=task_id,
        title=title,
        status=status,
        priority=priority,
        due_date=due_date,
        tags=tags,
    )

    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="TASK_UPDATED",
                aggregate_id=task_entity.id,
                aggregate_type="task",
                payload={
                    "task_id": task_entity.id,
                    "title": task_entity.title,
                    "status": task_entity.status,
                    "priority": task_entity.priority,
                    "due_date": task_entity.due_date,
                },
            )
        )

    return task_entity.model_dump()


@capability_registry.register(
    name="delete_task",
    group="tasks",
    description="Archive or delete a task by task ID or title.",
)
def delete_task(
    task_id_or_title: str,
    repository: Optional[TaskRepository] = None,
) -> Dict[str, Any]:
    """Delete or archive a task."""
    repo = repository or _get_default_task_repo()
    success = repo.delete_task(task_id_or_title.strip())

    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="TASK_DELETED",
                aggregate_id=task_id_or_title,
                aggregate_type="task",
                payload={"target": task_id_or_title},
            )
        )

    return {"success": success, "target": task_id_or_title}


@capability_registry.register(
    name="search_tasks",
    group="tasks",
    description="Search tasks by keyword or partial title.",
)
def search_tasks(
    query: str,
    limit: int = 10,
    repository: Optional[TaskRepository] = None,
) -> List[Dict[str, Any]]:
    """Search tasks by query string."""
    repo = repository or _get_default_task_repo()
    tasks = repo.search_tasks(query=query, limit=limit)
    return [t.model_dump() for t in tasks]
