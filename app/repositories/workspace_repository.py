"""Workspace and Second Brain repository contracts and Notion implementation.

Decouples second brain searching and document mutation from specific Notion APIs.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.repositories.base import RepositoryError, EntityNotFoundError


class WorkspaceDocument(BaseModel):
    """Standardized representation of a workspace/second-brain document."""
    id: str
    title: str
    url: Optional[str] = None
    snippet: Optional[str] = None
    created_time: Optional[str] = None
    last_edited_time: Optional[str] = None
    content: Optional[str] = None


class WorkspaceRepository(ABC):
    """Abstract interface for Second Brain and Workspace persistence."""

    @abstractmethod
    def search_workspace(self, query: str, limit: int = 5) -> List[WorkspaceDocument]:
        """Search workspace documents and second-brain entries."""
        pass

    @abstractmethod
    def append_entry(
        self,
        target_query: str,
        items: List[Dict[str, Any]],
        block_type: str = "bulleted_list_item",
        sender_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Append bullet items, paragraphs, or structured entries into a workspace page."""
        pass

    @abstractmethod
    def read_document(self, page_id_or_title: str) -> WorkspaceDocument:
        """Fetch full content and metadata for a workspace document."""
        pass


class NotionWorkspaceRepository(WorkspaceRepository):
    """Notion-backed workspace repository implementation."""

    def __init__(self, notion_client: Any):
        self.notion_client = notion_client

    def search_workspace(self, query: str, limit: int = 5) -> List[WorkspaceDocument]:
        try:
            from app.search_service import search_second_brain_notion
            results = search_second_brain_notion(query, self.notion_client, limit=limit)
            docs: List[WorkspaceDocument] = []
            for item in results:
                docs.append(
                    WorkspaceDocument(
                        id=item.get("page_id", "unknown"),
                        title=item.get("title", "Untitled Document"),
                        url=item.get("url"),
                        snippet=item.get("snippet") or item.get("content_preview"),
                        created_time=item.get("created_time"),
                        last_edited_time=item.get("last_edited_time"),
                    )
                )
            return docs
        except Exception as exc:
            raise RepositoryError(f"Failed to search workspace: {exc}") from exc

    def append_entry(
        self,
        target_query: str,
        items: List[Dict[str, Any]],
        block_type: str = "bulleted_list_item",
        sender_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            from app.schemas import WorkspaceEntryItem
            from app.workspace_service import add_entries_to_workspace_target
            
            entry_items = [
                WorkspaceEntryItem(title=it.get("title", str(it)), url=it.get("url"))
                if isinstance(it, dict) else WorkspaceEntryItem(title=str(it))
                for it in items
            ]
            
            result = add_entries_to_workspace_target(
                target_query=target_query,
                items=entry_items,
                block_type=block_type,
                notion_client=self.notion_client,
                sender_id=sender_id,
            )
            return result
        except Exception as exc:
            raise RepositoryError(f"Failed to append to workspace '{target_query}': {exc}") from exc

    def read_document(self, page_id_or_title: str) -> WorkspaceDocument:
        try:
            matches = self.search_workspace(page_id_or_title, limit=1)
            if not matches:
                raise EntityNotFoundError(f"Document '{page_id_or_title}' not found in workspace.")
            return matches[0]
        except EntityNotFoundError:
            raise
        except Exception as exc:
            raise RepositoryError(f"Failed to read workspace document: {exc}") from exc
