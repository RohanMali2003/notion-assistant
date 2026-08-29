"""Conversation Replay Engine.

Chrome DevTools-style turn inspection system for Ocean:
Captures user message, LLM prompt, tool calls, tool outputs, retries,
final response, latency, and status in SQLite for instant debugging and regression analysis.
"""

import json
import logging
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("ocean.replay")

DB_PATH = Path("data/ocean.db")


class ToolCallRecord(BaseModel):
    """Record of a single tool invocation within a turn."""
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    output: str = ""
    error: Optional[str] = None
    retry_count: int = 0
    duration_ms: float = 0.0


class ConversationTurnReplay(BaseModel):
    """Full execution trace of a conversational turn."""
    turn_id: str
    timestamp: str
    sender_id: str
    user_message: str
    prompt_context: Optional[str] = None
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    developer_traces: List[str] = Field(default_factory=list)
    final_response: str
    duration_ms: float
    status: str = "success"  # success, error, retried


class ConversationReplayStore:
    """SQLite-backed conversation replay recorder."""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._ensure_db()

    def _get_connection(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_replays (
                    turn_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    sender_id TEXT NOT NULL,
                    user_message TEXT NOT NULL,
                    prompt_context TEXT,
                    tool_calls_json TEXT NOT NULL,
                    developer_traces_json TEXT NOT NULL,
                    final_response TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_replays_sender_time 
                ON conversation_replays (sender_id, timestamp DESC)
                """
            )
            conn.commit()

    def record_turn(self, replay: ConversationTurnReplay) -> None:
        """Persist a complete turn replay into SQLite."""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO conversation_replays (
                        turn_id, timestamp, sender_id, user_message,
                        prompt_context, tool_calls_json, developer_traces_json,
                        final_response, duration_ms, status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        replay.turn_id,
                        replay.timestamp,
                        replay.sender_id,
                        replay.user_message,
                        replay.prompt_context,
                        json.dumps([t.model_dump() for t in replay.tool_calls]),
                        json.dumps(replay.developer_traces),
                        replay.final_response,
                        replay.duration_ms,
                        replay.status,
                    ),
                )
                conn.commit()
        except Exception as exc:
            logger.error("Failed to record conversation replay: %s", exc)

    def get_replay(self, turn_id: str) -> Optional[ConversationTurnReplay]:
        """Fetch a specific turn replay by ID."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM conversation_replays WHERE turn_id = ?",
                    (turn_id,),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                return self._row_to_replay(row)
        except Exception as exc:
            logger.error("Failed to fetch replay %s: %s", turn_id, exc)
            return None

    def get_recent_replays(self, limit: int = 15, sender_id: Optional[str] = None) -> List[ConversationTurnReplay]:
        """Fetch recent replays for debugging."""
        try:
            with self._get_connection() as conn:
                if sender_id:
                    cursor = conn.execute(
                        "SELECT * FROM conversation_replays WHERE sender_id = ? ORDER BY timestamp DESC LIMIT ?",
                        (sender_id, limit),
                    )
                else:
                    cursor = conn.execute(
                        "SELECT * FROM conversation_replays ORDER BY timestamp DESC LIMIT ?",
                        (limit,),
                    )
                return [self._row_to_replay(row) for row in cursor.fetchall()]
        except Exception as exc:
            logger.error("Failed to fetch recent replays: %s", exc)
            return []

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Calculate concrete, measurable operational metrics."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    """
                    SELECT 
                        COUNT(*) as total_turns,
                        AVG(duration_ms) as avg_latency_ms,
                        SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful_turns,
                        SUM(CASE WHEN status = 'error' THEN 1 ELSE 0 END) as error_turns
                    FROM conversation_replays
                    """
                )
                stats = dict(cursor.fetchone() or {})
                total = stats.get("total_turns", 0) or 0
                success = stats.get("successful_turns", 0) or 0
                
                return {
                    "total_turns": total,
                    "success_rate_pct": round((success / total * 100), 1) if total > 0 else 100.0,
                    "avg_latency_ms": round(stats.get("avg_latency_ms") or 0.0, 1),
                    "successful_turns": success,
                    "error_turns": stats.get("error_turns", 0) or 0,
                }
        except Exception as exc:
            logger.error("Failed to compute metrics: %s", exc)
            return {"total_turns": 0, "success_rate_pct": 100.0, "avg_latency_ms": 0.0}

    def _row_to_replay(self, row: sqlite3.Row) -> ConversationTurnReplay:
        raw_tools = json.loads(row["tool_calls_json"]) if row["tool_calls_json"] else []
        raw_traces = json.loads(row["developer_traces_json"]) if row["developer_traces_json"] else []
        return ConversationTurnReplay(
            turn_id=row["turn_id"],
            timestamp=row["timestamp"],
            sender_id=row["sender_id"],
            user_message=row["user_message"],
            prompt_context=row["prompt_context"],
            tool_calls=[ToolCallRecord(**t) for t in raw_tools],
            developer_traces=raw_traces,
            final_response=row["final_response"],
            duration_ms=row["duration_ms"],
            status=row["status"],
        )


# Global singleton replay recorder
replay_store = ConversationReplayStore()
