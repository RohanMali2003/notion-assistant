"""Thread-safe persistent conversational history, mutation audit stack, and state tracker.

Backed by SQLiteStateStore in `data/ocean.db`.
"""

from typing import Any, Dict, List, Optional

from app.core.state_store import DEFAULT_DB_PATH, SQLiteStateStore


class ConversationMemory(SQLiteStateStore):
    """Thread-safe persistent conversational history, mutation audit stack, and state tracker per sender."""

    def __init__(
        self,
        max_history: int = 6,
        ttl_seconds: int = 86400,
        db_path: str = DEFAULT_DB_PATH,
        cache_file: Optional[str] = None,  # Kept for backward compatibility
    ):
        super().__init__(
            db_path=db_path,
            max_history=max_history,
            max_mutations=10,
        )
        self._store = self  # Backward compatibility alias
        self.ttl_seconds = ttl_seconds

    def get_last_query_state(self, sender_id: str) -> Dict[str, Any]:
        """Backward compatibility alias for get_query_state."""
        return self.get_query_state(sender_id)


# Global singleton instance
conversation_memory = ConversationMemory()
