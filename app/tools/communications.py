"""Atomic communications and follow-up capabilities.
"""

from typing import Any, Dict, Optional

from app.core.event_bus import DomainEvent
from app.tools.registry import capability_registry


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="draft_communication",
    group="communications",
    description="Draft an email, message, or follow-up note for a contact or collaborator.",
)
def draft_communication(
    recipient: str,
    purpose: str,
    tone: str = "professional",
) -> Dict[str, Any]:
    """Draft a communication message."""
    draft_body = (
        f"Hi {recipient},\n\n"
        f"I wanted to follow up regarding {purpose}. "
        f"Looking forward to connecting.\n\n"
        f"Best regards,\nOcean"
    )
    return {
        "recipient": recipient,
        "purpose": purpose,
        "tone": tone,
        "draft_text": draft_body,
    }


@capability_registry.register(
    name="schedule_followup",
    group="communications",
    description="Create a follow-up task/reminder for a contact or lead.",
)
def schedule_followup(
    recipient: str,
    time_slot: str = "Tomorrow 9:00 AM",
    context: str = "Follow-up",
) -> Dict[str, Any]:
    """Schedule follow-up reminder."""
    from app.tools.tasks import create_task

    task_title = f"Follow up with {recipient} ({context}) [{time_slot}]"
    return create_task(title=task_title, priority="High")
