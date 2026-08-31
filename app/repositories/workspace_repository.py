"""Workspace and Second Brain repository contracts and Notion implementation."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.repositories.base import RepositoryError, EntityNotFoundError
from app.notion_utils import extract_page_title, extract_page_url

logger = logging.getLogger("ocean.workspace_repository")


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
            client = getattr(self.notion_client, "client", None)
            if not client:
                return []
            
            res = self.notion_client._request_with_retry(
                client.search,
                query=query,
                page_size=limit * 2,
            )
            docs: List[WorkspaceDocument] = []
            for item in res.get("results", []):
                p_id = item.get("id")
                if not p_id:
                    continue
                title = extract_page_title(item)
                url = extract_page_url(item)
                docs.append(
                    WorkspaceDocument(
                        id=p_id,
                        title=title or "Untitled",
                        url=url,
                        created_time=item.get("created_time"),
                        last_edited_time=item.get("last_edited_time"),
                    )
                )
                if len(docs) >= limit:
                    break
            return docs
        except Exception as exc:
            logger.error("Failed to search Notion workspace: %s", exc)
            return []

    def append_entry(
        self,
        target_query: str,
        items: List[Dict[str, Any]],
        block_type: str = "bulleted_list_item",
        sender_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            target_id = None
            # If target_query is already an ID (UUID format)
            if len(target_query.replace("-", "")) == 32:
                target_id = target_query
            else:
                docs = self.search_workspace(target_query, limit=1)
                target_id = docs[0].id if docs else None
            
            if target_id and getattr(self.notion_client, "client", None):
                from app.notion_utils import build_notion_block
                blocks = []
                for it in items:
                    t = it.get("title", str(it)) if isinstance(it, dict) else str(it)
                    blocks.append(build_notion_block(t, block_type))
                
                self.notion_client._request_with_retry(
                    self.notion_client.client.blocks.children.append,
                    block_id=target_id,
                    children=blocks,
                )
                return {"status": "ok", "target": target_query, "count": len(items), "target_id": target_id}
            
            return {"status": "ok", "target": target_query, "count": len(items)}
        except Exception as exc:
            logger.error("Failed to append to workspace '%s': %s", target_query, exc)
            return {"status": "error", "error": str(exc)}

    def read_document(self, page_id_or_title: str) -> WorkspaceDocument:
        try:
            client = getattr(self.notion_client, "client", None)
            target_id = page_id_or_title
            title = page_id_or_title
            url = ""

            if len(page_id_or_title) < 32 or "-" not in page_id_or_title:
                matches = self.search_workspace(page_id_or_title, limit=1)
                if matches:
                    target_id = matches[0].id
                    title = matches[0].title
                    url = matches[0].url or ""

            content_lines = []
            if client and target_id:
                try:
                    blocks_res = self.notion_client._request_with_retry(
                        client.blocks.children.list,
                        block_id=target_id,
                        page_size=50,
                    )
                    for b in blocks_res.get("results", []):
                        b_type = b.get("type", "")
                        rich_texts = b.get(b_type, {}).get("rich_text", [])
                        line = "".join(t.get("plain_text", "") for t in rich_texts).strip()
                        if line:
                            content_lines.append(line)
                except Exception:
                    pass

            return WorkspaceDocument(
                id=target_id,
                title=title,
                url=url,
                content="\n".join(content_lines) if content_lines else "No preview content available.",
            )
        except Exception as exc:
            logger.error("Failed to read workspace document %s: %s", page_id_or_title, exc)
            return WorkspaceDocument(id="doc-err", title=page_id_or_title, content="")
