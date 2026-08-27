"""In-Process Event Bus & SQLite Append-Only Event Log for Ocean Platform.

Provides:
- Strongly typed Domain Events with versioning, correlation_id, and causation_id
- Synchronous persistence to an immutable append-only `events` table in `data/ocean.db`
- In-process Async/Background subscriber fan-out with isolated error handling
- Event query and correlation tracing APIs
"""

import asyncio
import inspect
import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional

from app.core.logging import get_logger, get_request_context
from app.core.state_store import DEFAULT_DB_PATH

logger = get_logger("ocean.event_bus")


@dataclass
class DomainEvent:
    """Standardized immutable event record for Ocean platform operations."""

    event_type: str
    payload: Dict[str, Any]
    aggregate_id: Optional[str] = None
    aggregate_type: Optional[str] = None
    sender_id: Optional[str] = None
    event_id: str = field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:12]}")
    version: int = 1
    schema_version: str = "1.0"
    correlation_id: str = ""
    causation_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    def __post_init__(self):
        ctx = get_request_context()
        if not self.correlation_id:
            self.correlation_id = ctx.get("correlation_id") or ctx.get("request_id") or self.event_id
        if not self.causation_id:
            self.causation_id = ctx.get("causation_id") or ctx.get("request_id") or self.event_id
        if not self.sender_id:
            self.sender_id = ctx.get("sender_id") or ""


class EventBus:
    """Thread-safe event bus with synchronous SQLite event logging and async subscriber dispatch."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        self._subscribers: Dict[str, List[Callable[[DomainEvent], Any]]] = {}
        self._lock = threading.Lock()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the immutable append-only events table."""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    version INTEGER DEFAULT 1,
                    schema_version TEXT DEFAULT '1.0',
                    correlation_id TEXT,
                    causation_id TEXT,
                    sender_id TEXT,
                    aggregate_id TEXT,
                    aggregate_type TEXT,
                    payload_json TEXT NOT NULL,
                    metadata_json TEXT DEFAULT '{}',
                    timestamp REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_type_time
                    ON events(event_type, timestamp);
                CREATE INDEX IF NOT EXISTS idx_events_corr
                    ON events(correlation_id);
                CREATE INDEX IF NOT EXISTS idx_events_aggregate
                    ON events(aggregate_type, aggregate_id);
                """
            )
            conn.commit()
        finally:
            conn.close()

    def subscribe(self, event_type: str, handler: Callable[[DomainEvent], Any]) -> None:
        """Register a subscriber callback for a specific event_type or '*' for all events."""
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            if handler not in self._subscribers[event_type]:
                self._subscribers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: Callable[[DomainEvent], Any]) -> None:
        """Unregister a subscriber callback."""
        with self._lock:
            if event_type in self._subscribers and handler in self._subscribers[event_type]:
                self._subscribers[event_type].remove(handler)

    def publish(
        self,
        event_or_type: Any,
        payload: Optional[Dict[str, Any]] = None,
        aggregate_id: Optional[str] = None,
        aggregate_type: Optional[str] = None,
        sender_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> DomainEvent:
        """Synchronously persist the event and notify registered subscribers."""
        if isinstance(event_or_type, DomainEvent):
            event = event_or_type
        else:
            event = DomainEvent(
                event_type=str(event_or_type),
                payload=payload or {},
                aggregate_id=aggregate_id,
                aggregate_type=aggregate_type,
                sender_id=sender_id,
                metadata=metadata or {},
            )

        # 1. Synchronous Persistence to SQLite Event Log
        self._write_event_log(event)

        # 2. Fan-out to registered subscribers
        self._dispatch_subscribers(event)

        return event

    def _write_event_log(self, event: DomainEvent) -> None:
        """Synchronously write event record to SQLite."""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        try:
            payload_str = json.dumps(event.payload, ensure_ascii=False)
            meta_str = json.dumps(event.metadata, ensure_ascii=False)
            conn.execute(
                """
                INSERT INTO events (
                    id, event_type, version, schema_version,
                    correlation_id, causation_id, sender_id,
                    aggregate_id, aggregate_type, payload_json, metadata_json, timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.event_type,
                    event.version,
                    event.schema_version,
                    event.correlation_id,
                    event.causation_id,
                    event.sender_id,
                    event.aggregate_id,
                    event.aggregate_type,
                    payload_str,
                    meta_str,
                    event.timestamp,
                ),
            )
            conn.commit()
        except Exception as exc:
            logger.error("Failed to write event %s to event log: %s", event.event_id, exc)
        finally:
            conn.close()

    def _dispatch_subscribers(self, event: DomainEvent) -> None:
        """Invoke synchronous and schedule asynchronous subscribers with error isolation."""
        with self._lock:
            handlers = list(self._subscribers.get(event.event_type, [])) + list(self._subscribers.get("*", []))

        for handler in handlers:
            try:
                if inspect.iscoroutinefunction(handler):
                    # Asynchronous subscriber
                    try:
                        loop = asyncio.get_running_loop()
                        loop.create_task(handler(event))
                    except RuntimeError:
                        # No running event loop in current thread
                        pass
                else:
                    # Synchronous subscriber
                    handler(event)
            except Exception as exc:
                logger.warning(
                    "Event subscriber '%s' failed for event '%s': %s",
                    getattr(handler, "__name__", str(handler)),
                    event.event_type,
                    exc,
                )

    def get_recent_events(
        self,
        event_type: Optional[str] = None,
        limit: int = 50,
    ) -> List[DomainEvent]:
        """Query the most recent domain events from the SQLite log."""
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            if event_type:
                rows = conn.execute(
                    """
                    SELECT * FROM events
                    WHERE event_type = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                    """,
                    (event_type, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM events
                    ORDER BY timestamp DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()

            events = []
            for r in rows:
                try:
                    payload = json.loads(r["payload_json"])
                except Exception:
                    payload = {}
                try:
                    meta = json.loads(r["metadata_json"])
                except Exception:
                    meta = {}
                events.append(
                    DomainEvent(
                        event_id=r["id"],
                        event_type=r["event_type"],
                        version=r["version"],
                        schema_version=r["schema_version"],
                        correlation_id=r["correlation_id"] or "",
                        causation_id=r["causation_id"] or "",
                        sender_id=r["sender_id"] or "",
                        aggregate_id=r["aggregate_id"],
                        aggregate_type=r["aggregate_type"],
                        payload=payload,
                        metadata=meta,
                        timestamp=r["timestamp"],
                    )
                )
            return events
        finally:
            conn.close()

    def get_events_for_correlation(self, correlation_id: str) -> List[DomainEvent]:
        """Retrieve all events linked to a specific correlation ID (distributed trace)."""
        if not correlation_id:
            return []
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                """
                SELECT * FROM events
                WHERE correlation_id = ?
                ORDER BY timestamp ASC
                """,
                (correlation_id,),
            ).fetchall()
            events = []
            for r in rows:
                try:
                    payload = json.loads(r["payload_json"])
                except Exception:
                    payload = {}
                try:
                    meta = json.loads(r["metadata_json"])
                except Exception:
                    meta = {}
                events.append(
                    DomainEvent(
                        event_id=r["id"],
                        event_type=r["event_type"],
                        version=r["version"],
                        schema_version=r["schema_version"],
                        correlation_id=r["correlation_id"] or "",
                        causation_id=r["causation_id"] or "",
                        sender_id=r["sender_id"] or "",
                        aggregate_id=r["aggregate_id"],
                        aggregate_type=r["aggregate_type"],
                        payload=payload,
                        metadata=meta,
                        timestamp=r["timestamp"],
                    )
                )
            return events
        finally:
            conn.close()


# Global EventBus singleton
event_bus = EventBus()
