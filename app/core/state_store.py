"""Persistent SQLite State Store for Ocean Platform.

Provides ACID persistence for:
- Conversation Sessions & Message History
- Active Query States & Ordinal Lookups
- Pending Interactive Disambiguation Menus (with TTL)
- Mutation Audit & Rollback Stacks
"""

import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from typing import Any, Dict, List, Optional

from app.core.logging import get_logger

logger = get_logger("ocean.state_store")

DEFAULT_DB_PATH = os.path.join("data", "ocean.db")


class SQLiteStateStore:
    """Thread-safe SQLite persistent store for conversational and operational state."""

    def __init__(
        self,
        db_path: str = DEFAULT_DB_PATH,
        max_history: int = 10,
        max_mutations: int = 10,
        default_menu_ttl_seconds: int = 900,  # 15 minutes
    ):
        self.db_path = db_path
        self.max_history = max_history
        self.max_mutations = max_mutations
        self.default_menu_ttl_seconds = default_menu_ttl_seconds
        self._lock = threading.RLock()

        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    @contextmanager
    def _get_connection(self):
        """Yield an SQLite connection with WAL mode and row factory."""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Create tables and indexes if they do not exist."""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversation_sessions (
                    sender_id TEXT PRIMARY KEY,
                    created_at REAL NOT NULL,
                    last_active_at REAL NOT NULL,
                    metadata_json TEXT DEFAULT '{}'
                );

                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id TEXT PRIMARY KEY,
                    sender_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    module TEXT,
                    metadata_json TEXT DEFAULT '{}',
                    created_at REAL NOT NULL,
                    FOREIGN KEY (sender_id) REFERENCES conversation_sessions(sender_id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS idx_messages_sender_created
                    ON conversation_messages(sender_id, created_at);

                CREATE TABLE IF NOT EXISTS query_states (
                    sender_id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    updated_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS pending_menus (
                    sender_id TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS mutation_history (
                    id TEXT PRIMARY KEY,
                    sender_id TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    target_title TEXT,
                    affected_items_json TEXT DEFAULT '[]',
                    rollback_data_json TEXT DEFAULT '{}',
                    summary TEXT,
                    timestamp REAL NOT NULL,
                    applied INTEGER DEFAULT 1
                );
                CREATE INDEX IF NOT EXISTS idx_mutations_sender_time
                    ON mutation_history(sender_id, timestamp);

                CREATE TABLE IF NOT EXISTS idempotency_records (
                    key TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    response_text TEXT,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_idempotency_expires
                    ON idempotency_records(expires_at);

                CREATE TABLE IF NOT EXISTS daily_missions (
                    sender_id TEXT PRIMARY KEY,
                    mission_text TEXT NOT NULL,
                    status TEXT DEFAULT 'active',
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS active_workflows (
                    sender_id TEXT PRIMARY KEY,
                    workflow_type TEXT NOT NULL,
                    step TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS scheduled_reminders (
                    id TEXT PRIMARY KEY,
                    sender_id TEXT NOT NULL,
                    reminder_text TEXT NOT NULL,
                    trigger_at REAL NOT NULL,
                    created_at REAL NOT NULL,
                    channel TEXT DEFAULT 'whatsapp',
                    recipient TEXT,
                    status TEXT DEFAULT 'pending'
                );
                CREATE INDEX IF NOT EXISTS idx_reminders_trigger_status
                    ON scheduled_reminders(trigger_at, status);
                """
            )
            conn.commit()
        finally:
            conn.close()

    # -------------------------------------------------------------------------
    # Conversation Sessions & Messages
    # -------------------------------------------------------------------------

    def touch_session(self, sender_id: str) -> None:
        now = time.time()
        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO conversation_sessions (sender_id, created_at, last_active_at, metadata_json)
                VALUES (?, ?, ?, '{}')
                ON CONFLICT(sender_id) DO UPDATE SET last_active_at = excluded.last_active_at
                """,
                (sender_id, now, now),
            )

    def add_user_message(self, sender_id: str, text: str) -> None:
        if not sender_id or not text:
            return
        now = time.time()
        msg_id = f"msg_{uuid.uuid4().hex[:12]}"
        with self._lock, self._get_connection() as conn:
            self._ensure_session(conn, sender_id, now)
            conn.execute(
                """
                INSERT INTO conversation_messages (id, sender_id, role, content, module, metadata_json, created_at)
                VALUES (?, ?, 'user', ?, NULL, '{}', ?)
                """,
                (msg_id, sender_id, text.strip(), now),
            )
            self._trim_messages(conn, sender_id)

    def add_assistant_message(
        self,
        sender_id: str,
        text: str,
        module: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not sender_id or not text:
            return
        now = time.time()
        msg_id = f"msg_{uuid.uuid4().hex[:12]}"
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        with self._lock, self._get_connection() as conn:
            self._ensure_session(conn, sender_id, now)
            conn.execute(
                """
                INSERT INTO conversation_messages (id, sender_id, role, content, module, metadata_json, created_at)
                VALUES (?, ?, 'assistant', ?, ?, ?, ?)
                """,
                (msg_id, sender_id, text.strip(), module, meta_json, now),
            )
            self._trim_messages(conn, sender_id)

    def get_history(self, sender_id: str, max_turns: int = 4) -> List[Dict[str, Any]]:
        if not sender_id:
            return []
        with self._lock, self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT role, content, module, metadata_json, created_at
                FROM conversation_messages
                WHERE sender_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (sender_id, max_turns),
            ).fetchall()

            history = []
            for r in reversed(rows):
                try:
                    meta = json.loads(r["metadata_json"])
                except Exception:
                    meta = {}
                history.append({
                    "role": r["role"],
                    "content": r["content"],
                    "module": r["module"],
                    "metadata": meta,
                    "timestamp": r["created_at"],
                })
            return history

    def format_context_prompt(self, sender_id: str, max_turns: int = 4) -> str:
        """Formats the last N turns as conversational context for Gemini prompts."""
        turns = self.get_history(sender_id, max_turns=max_turns)
        if not turns:
            return ""

        formatted_lines = []
        for turn in turns:
            role_label = "User" if turn["role"] == "user" else "Assistant"
            content = turn.get("content", "")
            if len(content) > 300:
                content = content[:300] + "..."
            formatted_lines.append(f"{role_label}: {content}")

        return "\n".join(formatted_lines)

    def format_detailed_context_prompt(self, sender_id: str, max_turns: int = 6) -> str:
        """Formats the last N turns with full content (no truncation) for reasoning and QA."""
        turns = self.get_history(sender_id, max_turns=max_turns)
        if not turns:
            return ""

        formatted_lines = []
        for turn in turns:
            role_label = "User" if turn["role"] == "user" else "Assistant"
            content = turn.get("content", "")
            formatted_lines.append(f"{role_label}: {content}")

        return "\n".join(formatted_lines)

    def get_last_user_message(self, sender_id: str, skip_last_n: int = 0) -> Optional[str]:
        """Retrieve the text of the most recent user message, optionally skipping recent N user turns."""
        if not sender_id:
            return None
        with self._lock, self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT content FROM conversation_messages
                WHERE sender_id = ? AND role = 'user'
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (sender_id, skip_last_n + 1),
            ).fetchall()
            if len(rows) > skip_last_n:
                return rows[skip_last_n]["content"]
            return None

    def get_last_assistant_message(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve the most recent assistant message with module and metadata."""
        if not sender_id:
            return None
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT content, module, metadata_json, created_at
                FROM conversation_messages
                WHERE sender_id = ? AND role = 'assistant'
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (sender_id,),
            ).fetchone()
            if row:
                try:
                    meta = json.loads(row["metadata_json"])
                except Exception:
                    meta = {}
                return {
                    "content": row["content"],
                    "module": row["module"],
                    "metadata": meta,
                    "created_at": row["created_at"],
                }
            return None

    def _ensure_session(self, conn: sqlite3.Connection, sender_id: str, now: float) -> None:
        conn.execute(
            """
            INSERT INTO conversation_sessions (sender_id, created_at, last_active_at, metadata_json)
            VALUES (?, ?, ?, '{}')
            ON CONFLICT(sender_id) DO UPDATE SET last_active_at = excluded.last_active_at
            """,
            (sender_id, now, now),
        )

    def _trim_messages(self, conn: sqlite3.Connection, sender_id: str) -> None:
        """Keep only the most recent N messages for sender."""
        conn.execute(
            """
            DELETE FROM conversation_messages
            WHERE sender_id = ? AND id NOT IN (
                SELECT id FROM conversation_messages
                WHERE sender_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            )
            """,
            (sender_id, sender_id, self.max_history),
        )

    # -------------------------------------------------------------------------
    # Active Query State & Ordinals
    # -------------------------------------------------------------------------

    def get_query_state(self, sender_id: str) -> Dict[str, Any]:
        if not sender_id:
            return {}
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                "SELECT state_json FROM query_states WHERE sender_id = ?",
                (sender_id,),
            ).fetchone()
            if row:
                try:
                    return json.loads(row["state_json"])
                except Exception:
                    return {}
            return {}

    def update_query_state(self, sender_id: str, **kwargs) -> None:
        if not sender_id:
            return
        now = time.time()
        with self._lock, self._get_connection() as conn:
            state = self.get_query_state(sender_id)
            state.update(kwargs)
            conn.execute(
                """
                INSERT INTO query_states (sender_id, state_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(sender_id) DO UPDATE SET state_json = excluded.state_json, updated_at = excluded.updated_at
                """,
                (sender_id, json.dumps(state, ensure_ascii=False), now),
            )

    def set_last_query_results(self, sender_id: str, results: List[Dict[str, Any]]) -> None:
        self.update_query_state(sender_id, last_results=results)

    def get_last_query_results(self, sender_id: str) -> List[Dict[str, Any]]:
        state = self.get_query_state(sender_id)
        return list(state.get("last_results", []))

    # -------------------------------------------------------------------------
    # Pending Menus (with TTL Expiration)
    # -------------------------------------------------------------------------

    def set_pending_menu(
        self,
        sender_id: str,
        menu_payload: Dict[str, Any],
        ttl_seconds: Optional[int] = None,
    ) -> None:
        if not sender_id:
            return
        now = time.time()
        ttl = ttl_seconds if ttl_seconds is not None else self.default_menu_ttl_seconds
        expires_at = now + ttl
        payload_str = json.dumps(menu_payload, ensure_ascii=False)

        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO pending_menus (sender_id, payload_json, created_at, expires_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(sender_id) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    created_at = excluded.created_at,
                    expires_at = excluded.expires_at
                """,
                (sender_id, payload_str, now, expires_at),
            )

    def get_pending_menu(self, sender_id: str) -> Optional[Dict[str, Any]]:
        if not sender_id:
            return None
        now = time.time()
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                "SELECT payload_json, expires_at FROM pending_menus WHERE sender_id = ?",
                (sender_id,),
            ).fetchone()
            if not row:
                return None

            if row["expires_at"] < now:
                # Expired -> cleanup
                conn.execute("DELETE FROM pending_menus WHERE sender_id = ?", (sender_id,))
                return None

            try:
                return json.loads(row["payload_json"])
            except Exception:
                return None

    def clear_pending_menu(self, sender_id: str) -> None:
        if not sender_id:
            return
        with self._lock, self._get_connection() as conn:
            conn.execute("DELETE FROM pending_menus WHERE sender_id = ?", (sender_id,))

    # -------------------------------------------------------------------------
    # Mutation Audit & Rollback Stack
    # -------------------------------------------------------------------------

    def record_mutation(
        self,
        sender_id: str,
        action_type: str,
        target_title: str = "",
        affected_items: Optional[List[Dict[str, Any]]] = None,
        rollback_data: Optional[Dict[str, Any]] = None,
        summary: str = "",
    ) -> Dict[str, Any]:
        if not sender_id:
            return {}
        now = time.time()
        mutation_id = f"mut_{uuid.uuid4().hex[:8]}"
        affected_json = json.dumps(affected_items or [], ensure_ascii=False)
        rollback_json = json.dumps(rollback_data or {}, ensure_ascii=False)
        sum_text = summary or f"{action_type} on {target_title}"

        record = {
            "mutation_id": mutation_id,
            "timestamp": now,
            "action_type": action_type,
            "target_title": target_title,
            "affected_items": affected_items or [],
            "rollback_data": rollback_data or {},
            "summary": sum_text,
        }

        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO mutation_history (
                    id, sender_id, action_type, target_title,
                    affected_items_json, rollback_data_json, summary, timestamp, applied
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    mutation_id,
                    sender_id,
                    action_type,
                    target_title,
                    affected_json,
                    rollback_json,
                    sum_text,
                    now,
                ),
            )
            # Trim to max_mutations
            conn.execute(
                """
                DELETE FROM mutation_history
                WHERE sender_id = ? AND id NOT IN (
                    SELECT id FROM mutation_history
                    WHERE sender_id = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                )
                """,
                (sender_id, sender_id, self.max_mutations),
            )

        return record

    def get_last_mutation(self, sender_id: str) -> Optional[Dict[str, Any]]:
        if not sender_id:
            return None
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT id, action_type, target_title, affected_items_json, rollback_data_json, summary, timestamp
                FROM mutation_history
                WHERE sender_id = ? AND applied = 1
                ORDER BY timestamp DESC
                LIMIT 1
                """,
                (sender_id,),
            ).fetchone()
            if not row:
                return None
            return self._row_to_mutation(row)

    def pop_last_mutation(self, sender_id: str) -> Optional[Dict[str, Any]]:
        if not sender_id:
            return None
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT id, action_type, target_title, affected_items_json, rollback_data_json, summary, timestamp
                FROM mutation_history
                WHERE sender_id = ? AND applied = 1
                ORDER BY timestamp DESC
                LIMIT 1
                """,
                (sender_id,),
            ).fetchone()
            if not row:
                return None

            conn.execute("DELETE FROM mutation_history WHERE id = ?", (row["id"],))
            return self._row_to_mutation(row)

    def list_recent_mutations(self, sender_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not sender_id:
            return []
        with self._lock, self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, action_type, target_title, affected_items_json, rollback_data_json, summary, timestamp
                FROM mutation_history
                WHERE sender_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
                """,
                (sender_id, limit),
            ).fetchall()
            return [self._row_to_mutation(r) for r in rows]

    def _row_to_mutation(self, row: sqlite3.Row) -> Dict[str, Any]:
        try:
            affected = json.loads(row["affected_items_json"])
        except Exception:
            affected = []
        try:
            rollback = json.loads(row["rollback_data_json"])
        except Exception:
            rollback = {}
        return {
            "mutation_id": row["id"],
            "timestamp": row["timestamp"],
            "action_type": row["action_type"],
            "target_title": row["target_title"],
            "affected_items": affected,
            "rollback_data": rollback,
            "summary": row["summary"],
        }

    # -------------------------------------------------------------------------
    # Idempotency Tracking
    # -------------------------------------------------------------------------

    def check_idempotency(self, key: str) -> Optional[str]:
        """Check if an idempotency key was already processed and has not expired."""
        if not key:
            return None
        now = time.time()
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                "SELECT response_text, expires_at FROM idempotency_records WHERE key = ?",
                (key,),
            ).fetchone()
            if not row:
                return None
            if row["expires_at"] < now:
                conn.execute("DELETE FROM idempotency_records WHERE key = ?", (key,))
                return None
            return row["response_text"] or "ALREADY_PROCESSED"

    def record_idempotency(
        self,
        key: str,
        response_text: Optional[str] = None,
        ttl_seconds: int = 86400,
    ) -> None:
        """Store idempotency record to prevent duplicate processing on retries."""
        if not key:
            return
        now = time.time()
        expires_at = now + ttl_seconds
        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO idempotency_records (key, status, response_text, created_at, expires_at)
                VALUES (?, 'COMPLETED', ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    response_text = excluded.response_text,
                    expires_at = excluded.expires_at
                """,
                (key, response_text, now, expires_at),
            )

    # -------------------------------------------------------------------------
    # Daily Missions & Active Workflow Sessions
    # -------------------------------------------------------------------------

    def set_daily_mission(self, sender_id: str, mission_text: str, status: str = "active") -> None:
        """Store or update the sender's overarching daily mission."""
        if not sender_id or not mission_text:
            return
        now = time.time()
        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO daily_missions (sender_id, mission_text, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(sender_id) DO UPDATE SET
                    mission_text = excluded.mission_text,
                    status = excluded.status,
                    updated_at = excluded.updated_at
                """,
                (sender_id, mission_text.strip(), status, now, now),
            )

    def get_daily_mission(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve the current daily mission for sender."""
        if not sender_id:
            return None
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                "SELECT mission_text, status, created_at, updated_at FROM daily_missions WHERE sender_id = ?",
                (sender_id,),
            ).fetchone()
            if row:
                return {
                    "mission_text": row["mission_text"],
                    "status": row["status"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                }
            return None

    def clear_daily_mission(self, sender_id: str) -> None:
        if not sender_id:
            return
        with self._lock, self._get_connection() as conn:
            conn.execute("DELETE FROM daily_missions WHERE sender_id = ?", (sender_id,))

    def set_active_workflow(
        self,
        sender_id: str,
        workflow_type: str,
        step: str,
        state_data: Dict[str, Any],
        ttl_seconds: int = 1800,
    ) -> None:
        """Store active multi-turn workflow state."""
        if not sender_id:
            return
        now = time.time()
        expires_at = now + ttl_seconds
        state_str = json.dumps(state_data, ensure_ascii=False)
        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO active_workflows (sender_id, workflow_type, step, state_json, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(sender_id) DO UPDATE SET
                    workflow_type = excluded.workflow_type,
                    step = excluded.step,
                    state_json = excluded.state_json,
                    created_at = excluded.created_at,
                    expires_at = excluded.expires_at
                """,
                (sender_id, workflow_type, step, state_str, now, expires_at),
            )

    def get_active_workflow(self, sender_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve active workflow if not expired."""
        if not sender_id:
            return None
        now = time.time()
        with self._lock, self._get_connection() as conn:
            row = conn.execute(
                "SELECT workflow_type, step, state_json, expires_at FROM active_workflows WHERE sender_id = ?",
                (sender_id,),
            ).fetchone()
            if not row:
                return None
            if row["expires_at"] < now:
                conn.execute("DELETE FROM active_workflows WHERE sender_id = ?", (sender_id,))
                return None
            try:
                state = json.loads(row["state_json"])
            except Exception:
                state = {}
            return {
                "workflow_type": row["workflow_type"],
                "step": row["step"],
                "state": state,
            }

    def clear_active_workflow(self, sender_id: str) -> None:
        if not sender_id:
            return
        with self._lock, self._get_connection() as conn:
            conn.execute("DELETE FROM active_workflows WHERE sender_id = ?", (sender_id,))

    # -------------------------------------------------------------------------
    # Scheduled Reminders
    # -------------------------------------------------------------------------

    def schedule_reminder(
        self,
        sender_id: str,
        reminder_text: str,
        delay_seconds: float,
        channel: str = "whatsapp",
        recipient: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Persist a scheduled reminder to trigger in `delay_seconds`."""
        now = time.time()
        trigger_at = now + max(0.0, float(delay_seconds))
        reminder_id = f"rem_{uuid.uuid4().hex[:12]}"
        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO scheduled_reminders (id, sender_id, reminder_text, trigger_at, created_at, channel, recipient, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'pending')
                """,
                (reminder_id, sender_id, reminder_text.strip(), trigger_at, now, channel, recipient),
            )
        return {
            "reminder_id": reminder_id,
            "sender_id": sender_id,
            "reminder_text": reminder_text.strip(),
            "trigger_at": trigger_at,
            "delay_seconds": delay_seconds,
            "status": "pending",
        }

    def get_due_reminders(self, now: Optional[float] = None) -> List[Dict[str, Any]]:
        """Fetch all pending scheduled reminders whose trigger_at <= now."""
        current_time = now if now is not None else time.time()
        with self._lock, self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, sender_id, reminder_text, trigger_at, created_at, channel, recipient, status
                FROM scheduled_reminders
                WHERE trigger_at <= ? AND status = 'pending'
                ORDER BY trigger_at ASC
                """,
                (current_time,),
            ).fetchall()
            return [
                {
                    "id": r["id"],
                    "sender_id": r["sender_id"],
                    "reminder_text": r["reminder_text"],
                    "trigger_at": r["trigger_at"],
                    "created_at": r["created_at"],
                    "channel": r["channel"],
                    "recipient": r["recipient"],
                    "status": r["status"],
                }
                for r in rows
            ]

    def mark_reminder_dispatched(self, reminder_id: str) -> None:
        """Mark a scheduled reminder as completed/dispatched."""
        with self._lock, self._get_connection() as conn:
            conn.execute(
                "UPDATE scheduled_reminders SET status = 'completed' WHERE id = ?",
                (reminder_id,),
            )

    def cancel_scheduled_reminders(self, sender_id: str) -> int:
        """Cancel all pending scheduled reminders for a sender."""
        with self._lock, self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE scheduled_reminders SET status = 'cancelled' WHERE sender_id = ? AND status = 'pending'",
                (sender_id,),
            )
            return cursor.rowcount

    # -------------------------------------------------------------------------
    # Clear / Maintenance
    # -------------------------------------------------------------------------

    def clear(self, sender_id: Optional[str] = None) -> None:
        with self._lock, self._get_connection() as conn:
            if sender_id:
                conn.execute("DELETE FROM conversation_messages WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM conversation_sessions WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM query_states WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM pending_menus WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM mutation_history WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM daily_missions WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM active_workflows WHERE sender_id = ?", (sender_id,))
                conn.execute("DELETE FROM scheduled_reminders WHERE sender_id = ?", (sender_id,))
            else:
                conn.execute("DELETE FROM conversation_messages")
                conn.execute("DELETE FROM conversation_sessions")
                conn.execute("DELETE FROM query_states")
                conn.execute("DELETE FROM pending_menus")
                conn.execute("DELETE FROM mutation_history")
                conn.execute("DELETE FROM idempotency_records")
                conn.execute("DELETE FROM daily_missions")
                conn.execute("DELETE FROM active_workflows")
                conn.execute("DELETE FROM scheduled_reminders")
