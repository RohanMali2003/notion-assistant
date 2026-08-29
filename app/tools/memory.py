"""Atomic graph and user memory capabilities.
"""

from typing import Any, Dict, List, Optional

from app.core.event_bus import DomainEvent
from app.graph_memory_service import graph_memory
from app.tools.registry import capability_registry


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="query_graph",
    group="memory",
    description="Query graph memory for entity relationships, collaborators, projects, and facts.",
)
def query_graph(query_or_entity: str) -> Dict[str, Any]:
    """Query graph memory for relevant contextual facts."""
    ctx = graph_memory.format_graph_context_for_prompt(query_or_entity)
    return {"entity_query": query_or_entity, "context": ctx}


@capability_registry.register(
    name="remember_fact",
    group="memory",
    description="Store a new fact, relationship, or entity attribute into long-term graph memory.",
)
def remember_fact(
    subject: str,
    predicate: str,
    object_val: str,
) -> Dict[str, Any]:
    """Record an entity relationship or fact into graph memory."""
    # Index into graph memory
    graph_memory.index_raw_text(f"{subject} {predicate} {object_val}", source_module="MEMORY")

    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="MEMORY_FACT_STORED",
                aggregate_id=subject,
                aggregate_type="memory",
                payload={"subject": subject, "predicate": predicate, "object": object_val},
            )
        )

    return {"status": "success", "subject": subject, "predicate": predicate, "object": object_val}
