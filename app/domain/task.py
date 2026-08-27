"""Pure Python Dataclass Domain Model and TaskStore Protocol for Tasks.

Zero external dependencies: no Notion SDK, no FastAPI, no Pydantic.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol


@dataclass
class Task:
    """Pure domain entity representing a Task."""

    id: str
    title: str
    status: str = "To Do"
    priority: Optional[str] = None
    due_date: Optional[str] = None
    url: Optional[str] = None
    project_id: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def is_completed(self) -> bool:
        return self.status.lower() in ("done", "completed", "closed")

    @property
    def is_in_progress(self) -> bool:
        return self.status.lower() in ("in progress", "doing", "active")


class TaskStore(Protocol):
    """Store interface for persisting and querying Tasks."""

    def get_task(self, task_id: str) -> Optional[Task]:
        ...

    def query_today_tasks(self, priority: Optional[str] = None) -> List[Task]:
        ...

    def update_task_status(self, task_id: str, status: str) -> Optional[Task]:
        ...

    def create_task(
        self,
        title: str,
        status: str = "To Do",
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Task:
        ...

    def archive_task(self, task_id: str) -> bool:
        ...
