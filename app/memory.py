"""Thread-safe persistent conversational history, mutation audit stack, and state tracker.

Backed by SQLiteStateStore in `data/ocean.db`.
"""

import os
import threading
import time
from typing import Any, Dict, List, Optional

from app.core.state_store import DEFAULT_DB_PATH, SQLiteStateStore


class ConversationMemory:
    """Thread-safe persistent conversational history, mutation audit stack, and state tracker per sender."""

    def __init__(
        self,
        max_history: int = 6,
        ttl_seconds: int = 86400,
        db_path: str = DEFAULT_DB_PATH,
        cache_file: Optional[str] = None,  # Kept for backward compatibility
    ):
        self._store = SQLiteStateStore(
            db_path=db_path,
            max_history=max_history,
            max_mutations=10,
        )
        self.max_history = max_history
        self.max_mutations = 10
        self.ttl_seconds = ttl_seconds
        self.db_path = db_path

    def add_user_message(self, sender_id: str, text: str) -> None:
        self._store.add_user_message(sender_id, text)

    def add_assistant_message(
        self,
        sender_id: str,
        text: str,
        module: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._store.add_assistant_message(sender_id, text, module=module, metadata=metadata)

    def get_history(self, sender_id: str, max_turns: int = 4) -> List[Dict[str, Any]]:
        return self._store.get_history(sender_id, max_turns=max_turns)

    def format_context_prompt(self, sender_id: str, max_turns: int = 4) -> str:
        """Formats the last N turns as conversational context for Gemini prompts."""
        turns = self.get_history(sender_id, max_turns=max_turns)
        if not turns:
            return ""

        formatted_lines = []
        for turn in turns:
            role_label = "User" if turn["role"] == "user" else "Assistant"
            content = turn.get("content", "")
            # Truncate very long messages for prompt compactness
            if len(content) > 300:
                content = content[:300] + "..."
            formatted_lines.append(f"{role_label}: {content}")

        return "\n".join(formatted_lines)

    def get_last_query_state(self, sender_id: str) -> Dict[str, Any]:
        return self._store.get_query_state(sender_id)

    def update_query_state(self, sender_id: str, **kwargs) -> None:
        self._store.update_query_state(sender_id, **kwargs)

    def set_last_query_results(self, sender_id: str, results: List[Dict[str, Any]]) -> None:
        """Store the list of task dicts returned by the latest query for ordinal referencing."""
        self._store.set_last_query_results(sender_id, results)

    def get_last_query_results(self, sender_id: str) -> List[Dict[str, Any]]:
        """Retrieve stored task dicts from latest task query for sender."""
        return self._store.get_last_query_results(sender_id)

    def set_pending_menu(
        self,
        sender_id: str,
        menu_payload: Dict[str, Any],
        ttl_seconds: Optional[int] = None,
    ) -> None:
        """Store pending interactive selection menu options for ambiguous matching resolution."""
        self._store.set_pending_menu(sender_id, menu_payload, ttl_seconds=ttl_seconds)

    def get_pending_menu(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve active pending selection menu payload for sender if present."""
        return self._store.get_pending_menu(sender_id)

    def clear_pending_menu(self, sender_id: str) -> None:
        """Clear active pending menu payload for sender."""
        self._store.clear_pending_menu(sender_id)

    def record_mutation(
        self,
        sender_id: str,
        action_type: str,
        target_title: str = "",
        affected_items: Optional[List[Dict[str, Any]]] = None,
        rollback_data: Optional[Dict[str, Any]] = None,
        summary: str = "",
    ) -> Dict[str, Any]:
        """Record an atomic mutating side-effect (task created, row added, property modified) for rollback."""
        return self._store.record_mutation(
            sender_id=sender_id,
            action_type=action_type,
            target_title=target_title,
            affected_items=affected_items,
            rollback_data=rollback_data,
            summary=summary,
        )

    def get_last_mutation(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve the most recent mutation record for sender without popping."""
        return self._store.get_last_mutation(sender_id)

    def pop_last_mutation(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve and remove the most recent mutation record for sender after rolling back."""
        return self._store.pop_last_mutation(sender_id)

    def list_recent_mutations(self, sender_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve list of recent mutation records for sender."""
        return self._store.list_recent_mutations(sender_id, limit=limit)

    def clear(self, sender_id: Optional[str] = None) -> None:
        self._store.clear(sender_id)


# Global singleton instance
conversation_memory = ConversationMemory()
