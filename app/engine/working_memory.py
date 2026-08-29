"""Ephemeral Session Working Memory for Ocean Core.

Maintains live, in-turn context (active entity, in-progress draft, active workflow,
temporary assumptions) that naturally expires with conversational inactivity.
"""

import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class WorkingMemorySession(BaseModel):
    """Ephemeral in-session state for a single user/channel session."""
    sender_id: str
    active_entity: Optional[Dict[str, Any]] = None
    active_draft: Optional[Dict[str, Any]] = None
    active_workflow: Optional[Dict[str, Any]] = None
    temporary_assumptions: List[str] = Field(default_factory=list)
    recent_turns: List[Dict[str, str]] = Field(default_factory=list)
    last_activity_time: float = Field(default_factory=time.time)

    def is_expired(self, ttl_seconds: float = 3600.0) -> bool:
        """Check if working memory has decayed due to session inactivity."""
        return (time.time() - self.last_activity_time) > ttl_seconds

    def touch(self) -> None:
        """Update last active timestamp."""
        self.last_activity_time = time.time()


class WorkingMemoryStore:
    """In-memory store for active session working memories."""

    def __init__(self, session_ttl: float = 3600.0):
        self.session_ttl = session_ttl
        self._sessions: Dict[str, WorkingMemorySession] = {}

    def get_session(self, sender_id: str) -> WorkingMemorySession:
        """Get or initialize working memory session for sender."""
        session = self._sessions.get(sender_id)
        if not session or session.is_expired(self.session_ttl):
            session = WorkingMemorySession(sender_id=sender_id)
            self._sessions[sender_id] = session
        session.touch()
        return session

    def set_active_entity(self, sender_id: str, entity_name: str, entity_type: str = "general", metadata: Optional[Dict[str, Any]] = None) -> None:
        """Set the active focus entity currently being discussed."""
        session = self.get_session(sender_id)
        session.active_entity = {
            "name": entity_name,
            "type": entity_type,
            "metadata": metadata or {},
            "set_at": time.time(),
        }

    def set_active_draft(self, sender_id: str, recipient: str, purpose: str, content: str) -> None:
        """Store an in-progress draft (email, memo, action item)."""
        session = self.get_session(sender_id)
        session.active_draft = {
            "recipient": recipient,
            "purpose": purpose,
            "content": content,
            "updated_at": time.time(),
        }

    def clear_active_draft(self, sender_id: str) -> None:
        """Clear active draft after sending or dismissing."""
        session = self.get_session(sender_id)
        session.active_draft = None

    def add_assumption(self, sender_id: str, assumption: str) -> None:
        """Add a temporary working assumption."""
        session = self.get_session(sender_id)
        if assumption not in session.temporary_assumptions:
            session.temporary_assumptions.append(assumption)

    def clear_assumptions(self, sender_id: str) -> None:
        """Clear working assumptions."""
        session = self.get_session(sender_id)
        session.temporary_assumptions.clear()

    def add_turn(self, sender_id: str, role: str, content: str, max_turns: int = 6) -> None:
        """Record a conversational turn."""
        session = self.get_session(sender_id)
        session.recent_turns.append({"role": role, "content": content, "timestamp": str(time.time())})
        if len(session.recent_turns) > max_turns:
            session.recent_turns = session.recent_turns[-max_turns:]

    def format_working_context_prompt(self, sender_id: str) -> str:
        """Format live working memory into a prompt block for reasoning."""
        session = self.get_session(sender_id)
        sections = []
        if session.active_entity:
            sections.append(f"Active Subject / Entity: {session.active_entity.get('name')} ({session.active_entity.get('type')})")
        if session.active_draft:
            purpose = session.active_draft.get('purpose', 'Draft')
            recipient = session.active_draft.get('recipient', 'Contact')
            content = session.active_draft.get('content', '')
            sections.append(f"In-Progress Draft ({purpose}) for {recipient}: '{content}'")
        if session.temporary_assumptions:
            assumptions_str = "; ".join(session.temporary_assumptions)
            sections.append(f"Working Assumptions: {assumptions_str}")
        return "\n".join(sections) if sections else "None"


working_memory = WorkingMemoryStore()
