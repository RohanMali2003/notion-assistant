"""Durable Executive State Model and Persistence for Ocean Platform.

Maintains a continuously updated, persistent model of reality:
Mission, Current Phase, Lead Domino, Biggest Bottleneck, Current Bet, Greatest Risk, Momentum.
"""

import json
import os
import sqlite3
import time
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

from app.core.state_store import DEFAULT_DB_PATH


class ExecutiveState(BaseModel):
    """Structured persistent reality model."""
    sender_id: str
    mission: Optional[str] = None
    current_phase: Optional[str] = "Discovery & Momentum"
    lead_domino: Optional[str] = None
    biggest_bottleneck: Optional[str] = None
    current_bet: Optional[str] = None
    greatest_risk: Optional[str] = None
    confidence: float = 0.85
    momentum: str = "stable"  # increasing, stable, stalling
    updated_at: float = Field(default_factory=time.time)


class ExecutiveStateStore:
    """SQLite-backed persistent store for Executive State."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS executive_state (
                    sender_id TEXT PRIMARY KEY,
                    mission TEXT,
                    current_phase TEXT,
                    lead_domino TEXT,
                    biggest_bottleneck TEXT,
                    current_bet TEXT,
                    greatest_risk TEXT,
                    confidence REAL DEFAULT 0.85,
                    momentum TEXT DEFAULT 'stable',
                    updated_at REAL NOT NULL
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    def get_state(self, sender_id: str) -> ExecutiveState:
        """Fetch current executive state for user, creating default if not exists."""
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        try:
            cur = conn.execute(
                """
                SELECT mission, current_phase, lead_domino, biggest_bottleneck,
                       current_bet, greatest_risk, confidence, momentum, updated_at
                FROM executive_state WHERE sender_id = ?
                """,
                (sender_id,),
            )
            row = cur.fetchone()
            if row:
                return ExecutiveState(
                    sender_id=sender_id,
                    mission=row[0],
                    current_phase=row[1],
                    lead_domino=row[2],
                    biggest_bottleneck=row[3],
                    current_bet=row[4],
                    greatest_risk=row[5],
                    confidence=row[6] if row[6] is not None else 0.85,
                    momentum=row[7] or "stable",
                    updated_at=row[8],
                )
            # Default state
            default_state = ExecutiveState(sender_id=sender_id)
            self.save_state(default_state)
            return default_state
        finally:
            conn.close()

    def save_state(self, state: ExecutiveState) -> None:
        """Persist updated executive state to SQLite."""
        state.updated_at = time.time()
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO executive_state (
                    sender_id, mission, current_phase, lead_domino, biggest_bottleneck,
                    current_bet, greatest_risk, confidence, momentum, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    state.sender_id,
                    state.mission,
                    state.current_phase,
                    state.lead_domino,
                    state.biggest_bottleneck,
                    state.current_bet,
                    state.greatest_risk,
                    state.confidence,
                    state.momentum,
                    state.updated_at,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def update_fields(self, sender_id: str, **kwargs: Any) -> ExecutiveState:
        """Update specific fields on executive state."""
        state = self.get_state(sender_id)
        for k, v in kwargs.items():
            if hasattr(state, k) and v is not None:
                setattr(state, k, v)
        self.save_state(state)
        return state

    def format_executive_summary(self, sender_id: str) -> str:
        """Format reality model summary for context injection."""
        state = self.get_state(sender_id)
        parts = [
            f"Active Mission: {state.mission or 'None specified'}",
            f"Current Phase: {state.current_phase or 'General'}",
            f"Lead Domino: {state.lead_domino or 'Unassigned'}",
            f"Primary Bottleneck: {state.biggest_bottleneck or 'None identified'}",
            f"Current Bet: {state.current_bet or 'None'}",
            f"Greatest Risk: {state.greatest_risk or 'Low'}",
            f"Momentum: {state.momentum.capitalize()} (Confidence: {int(state.confidence * 100)}%)",
        ]
        return "\n".join(parts)


executive_state_store = ExecutiveStateStore()
