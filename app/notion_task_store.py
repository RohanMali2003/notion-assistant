"""Notion-backed TaskStore implementation and FakeTaskStore test double.

Converts between Notion API page representations and pure domain Task dataclasses.
"""

import uuid
from typing import Any, Dict, List, Optional

from app.domain.task import Task, TaskStore
from app.notion_client import NotionAssistantClient
from app.notion_utils import (
    extract_page_due_date,
    extract_page_priority,
    extract_page_status,
    extract_page_tags,
    extract_page_title,
    extract_page_url,
)


class NotionTaskStore(TaskStore):
    """Production TaskStore backed by Notion API client."""

    def __init__(self, notion_client: Optional[NotionAssistantClient] = None):
        self.notion_client = notion_client or NotionAssistantClient()

    def _page_to_task(self, page: Dict[str, Any]) -> Task:
        page_id = page.get("id", "")
        title = extract_page_title(page) or "Untitled Task"
        status = extract_page_status(page) or "To Do"
        priority = extract_page_priority(page)
        due_date = extract_page_due_date(page)
        url = page.get("url") or f"https://www.notion.so/{page_id.replace('-', '')}"
        tags = extract_page_tags(page)

        return Task(
            id=page_id,
            title=title,
            status=status,
            priority=priority,
            due_date=due_date,
            url=url,
            tags=tags,
            metadata={"raw_page": page},
        )

    def get_task(self, task_id: str) -> Optional[Task]:
        try:
            page = self.notion_client.client.pages.retrieve(page_id=task_id)
            if page and not page.get("archived", False):
                return self._page_to_task(page)
        except Exception:
            pass
        return None

    def query_today_tasks(self, priority: Optional[str] = None) -> List[Task]:
        pages = self.notion_client.query_tasks_due_today(priority=priority)
        return [self._page_to_task(p) for p in pages if isinstance(p, dict)]

    def update_task_status(self, task_id: str, status: str) -> Optional[Task]:
        try:
            updated_page = self.notion_client.client.pages.update(
                page_id=task_id,
                properties={"Status": {"status": {"name": status}}},
            )
            return self._page_to_task(updated_page)
        except Exception:
            return None

    def create_task(
        self,
        title: str,
        status: str = "To Do",
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Task:
        created_page = self.notion_client.create_task(
            title=title,
            due_date=due_date,
            priority=priority,
            tags=tags,
        )
        return self._page_to_task(created_page)

    def archive_task(self, task_id: str) -> bool:
        try:
            self.notion_client.client.pages.update(page_id=task_id, archived=True)
            return True
        except Exception:
            return False


class FakeTaskStore(TaskStore):
    """In-memory TaskStore for fast, isolated unit testing without Notion network calls."""

    def __init__(self):
        self._tasks: Dict[str, Task] = {}

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def query_today_tasks(self, priority: Optional[str] = None) -> List[Task]:
        tasks = list(self._tasks.values())
        if priority:
            tasks = [t for t in tasks if t.priority and t.priority.lower() == priority.lower()]
        return tasks

    def update_task_status(self, task_id: str, status: str) -> Optional[Task]:
        if task_id in self._tasks:
            self._tasks[task_id].status = status
            return self._tasks[task_id]
        return None

    def create_task(
        self,
        title: str,
        status: str = "To Do",
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Task:
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        task = Task(
            id=task_id,
            title=title,
            status=status,
            priority=priority,
            due_date=due_date,
            url=f"https://www.notion.so/{task_id}",
            tags=tags or [],
        )
        self._tasks[task_id] = task
        return task

    def archive_task(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
