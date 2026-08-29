"""Atomic workspace and second-brain capabilities.
"""

from typing import Any, Dict, List, Optional

from app.core.event_bus import DomainEvent
from app.repositories.workspace_repository import NotionWorkspaceRepository, WorkspaceRepository
from app.tools.registry import capability_registry


def _get_default_workspace_repo() -> WorkspaceRepository:
    from app.notion_client import NotionAssistantClient
    client = NotionAssistantClient()
    return NotionWorkspaceRepository(client)


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="search_workspace",
    group="workspace",
    description="Search second-brain documents and workspace pages for keywords or concepts.",
)
def search_workspace(
    query: str,
    limit: int = 5,
    repository: Optional[WorkspaceRepository] = None,
) -> List[Dict[str, Any]]:
    """Search second brain workspace."""
    repo = repository or _get_default_workspace_repo()
    docs = repo.search_workspace(query=query, limit=limit)
    return [d.model_dump() for d in docs]


@capability_registry.register(
    name="append_workspace_entry",
    group="workspace",
    description="Append bulleted items or notes into a target workspace page or document.",
)
def append_workspace_entry(
    target_query: str,
    items: List[str],
    block_type: str = "bulleted_list_item",
    repository: Optional[WorkspaceRepository] = None,
) -> Dict[str, Any]:
    """Append entries to a workspace document and publish WORKSPACE_ENTRY_APPENDED."""
    repo = repository or _get_default_workspace_repo()
    dict_items = [{"title": it} for it in items]
    res = repo.append_entry(
        target_query=target_query,
        items=dict_items,
        block_type=block_type,
    )

    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="WORKSPACE_ENTRY_APPENDED",
                aggregate_id=target_query,
                aggregate_type="workspace",
                payload={"target": target_query, "items": items},
            )
        )

    return res


@capability_registry.register(
    name="read_workspace_doc",
    group="workspace",
    description="Read the contents and summary of a workspace document by title or ID.",
)
def read_workspace_doc(
    page_id_or_title: str,
    repository: Optional[WorkspaceRepository] = None,
) -> Dict[str, Any]:
    """Read a document from workspace."""
    repo = repository or _get_default_workspace_repo()
    doc = repo.read_document(page_id_or_title)
    return doc.model_dump()
