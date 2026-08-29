"""Task repository contracts and Notion implementation.

Decouples task capabilities from the Notion API and data model.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.repositories.base import RepositoryError, EntityNotFoundError


class TaskEntity(BaseModel):
    """Standardized task entity representation across repositories."""
    id: str
    title: str
    status: str = "To Do"
    priority: str = "Medium"
    due_date: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    url: Optional[str] = None
    properties: Dict[str, Any] = Field(default_factory=dict)


class TaskRepository(ABC):
    """Abstract interface for Task persistence and querying."""

    @abstractmethod
    def create_task(
        self,
        title: str,
        priority: str = "Medium",
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> TaskEntity:
        """Create a new task and return the created entity."""
        pass

    @abstractmethod
    def get_today_tasks(self) -> List[TaskEntity]:
        """Fetch tasks scheduled or due today."""
        pass

    @abstractmethod
    def search_tasks(self, query: str, limit: int = 10) -> List[TaskEntity]:
        """Search tasks by title or content."""
        pass

    @abstractmethod
    def complete_task(self, task_id_or_title: str) -> TaskEntity:
        """Mark a task as completed/done."""
        pass

    @abstractmethod
    def update_task(
        self,
        task_id: str,
        title: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> TaskEntity:
        """Update properties of an existing task."""
        pass

    @abstractmethod
    def delete_task(self, task_id_or_title: str) -> bool:
        """Archive or delete a task."""
        pass


class NotionTaskRepository(TaskRepository):
    """Notion-backed task repository implementing the TaskRepository contract."""

    def __init__(self, notion_client: Any):
        self.notion_client = notion_client

    def _convert_dict_to_entity(self, item: Dict[str, Any]) -> TaskEntity:
        return TaskEntity(
            id=item.get("id") or item.get("page_id") or "unknown",
            title=item.get("title") or item.get("Task") or "Untitled",
            status=item.get("status") or item.get("Status") or "To Do",
            priority=item.get("priority") or item.get("Priority") or "Medium",
            due_date=item.get("due_date") or item.get("Due Date") or item.get("due"),
            tags=item.get("tags") or item.get("Tags") or [],
            url=item.get("url") or item.get("page_url"),
            properties=item,
        )

    def create_task(
        self,
        title: str,
        priority: str = "Medium",
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> TaskEntity:
        try:
            res = self.notion_client.add_task(
                task_text=title,
                priority=priority,
                due_date=due_date,
                tags=tags,
            )
            if isinstance(res, dict):
                return self._convert_dict_to_entity(res)
            return TaskEntity(
                id=getattr(res, "id", "created"),
                title=title,
                priority=priority,
                due_date=due_date,
                tags=tags or [],
            )
        except Exception as exc:
            raise RepositoryError(f"Failed to create task in Notion: {exc}") from exc

    def get_today_tasks(self) -> List[TaskEntity]:
        try:
            raw_tasks = self.notion_client.get_tasks_due_today()
            return [self._convert_dict_to_entity(t) for t in raw_tasks]
        except Exception as exc:
            raise RepositoryError(f"Failed to fetch today tasks from Notion: {exc}") from exc

    def search_tasks(self, query: str, limit: int = 10) -> List[TaskEntity]:
        try:
            if hasattr(self.notion_client, "search_tasks"):
                raw_tasks = self.notion_client.search_tasks(query)
            elif hasattr(self.notion_client, "query_tasks_database"):
                raw_tasks = self.notion_client.query_tasks_database(query=query)
            else:
                raw_tasks = []
            return [self._convert_dict_to_entity(t) for t in (raw_tasks or [])[:limit]]
        except Exception as exc:
            raise RepositoryError(f"Failed to search tasks in Notion: {exc}") from exc

    def complete_task(self, task_id_or_title: str) -> TaskEntity:
        try:
            # If it's a page_id (UUID-like or found directly)
            page_id = task_id_or_title
            title = task_id_or_title
            
            # Find task if title given
            if len(task_id_or_title) < 32 or " " in task_id_or_title:
                matches = self.search_tasks(task_id_or_title, limit=1)
                if matches:
                    page_id = matches[0].id
                    title = matches[0].title
                else:
                    raise EntityNotFoundError(f"Task '{task_id_or_title}' not found to complete.")

            if hasattr(self.notion_client, "mark_task_done"):
                self.notion_client.mark_task_done(page_id)
            elif self.notion_client.client:
                self.notion_client.client.pages.update(
                    page_id=page_id,
                    properties={"Status": {"status": {"name": "Done"}}},
                )
            return TaskEntity(id=page_id, title=title, status="Done")
        except EntityNotFoundError:
            raise
        except Exception as exc:
            raise RepositoryError(f"Failed to complete task in Notion: {exc}") from exc

    def update_task(
        self,
        task_id: str,
        title: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> TaskEntity:
        try:
            properties: Dict[str, Any] = {}
            if status:
                properties["Status"] = {"status": {"name": status}}
            if priority:
                properties["Priority"] = {"select": {"name": priority}}
            if title:
                properties["Task"] = {"title": [{"text": {"content": title}}]}
            if due_date:
                properties["Due Date"] = {"date": {"start": due_date}}
            if tags:
                properties["Tags"] = {"multi_select": [{"name": t} for t in tags]}

            if self.notion_client.client:
                self.notion_client.client.pages.update(page_id=task_id, properties=properties)

            return TaskEntity(
                id=task_id,
                title=title or "Updated Task",
                status=status or "To Do",
                priority=priority or "Medium",
                due_date=due_date,
                tags=tags or [],
            )
        except Exception as exc:
            raise RepositoryError(f"Failed to update task in Notion: {exc}") from exc

    def delete_task(self, task_id_or_title: str) -> bool:
        try:
            page_id = task_id_or_title
            if len(task_id_or_title) < 32 or " " in task_id_or_title:
                matches = self.search_tasks(task_id_or_title, limit=1)
                if matches:
                    page_id = matches[0].id
                else:
                    raise EntityNotFoundError(f"Task '{task_id_or_title}' not found to delete.")

            if self.notion_client.client:
                self.notion_client.client.pages.update(page_id=page_id, archived=True)
            return True
        except EntityNotFoundError:
            raise
        except Exception as exc:
            raise RepositoryError(f"Failed to delete/archive task in Notion: {exc}") from exc
