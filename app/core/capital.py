"""Seven-Dimensional Capital Accounting Model for Ocean.

Treats time, attention, and work as capital allocation rather than mere task productivity.
Tracks multi-capital state transitions across 7 core assets:
1. Technical Capital (Distributed systems, AI infra, codebase depth)
2. Financial Capital (Cashflow, runway, net worth, equity)
3. Social Capital (Trust, relationships, mentors, collaborators)
4. Reputational Capital (External recognition, citations, open source reach)
5. Knowledge Capital (Mental models, papers absorbed, heuristics)
6. Execution Capital (Focus speed, shipping rhythm, low-friction habits)
7. Health & Energy Capital (Cognitive stamina, sleep, physical vitality)
"""

from datetime import datetime, timedelta, timezone
import json
import logging
import math
import os
import shutil
import tempfile
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("notion-assistant.core.capital")

DEFAULT_CAPITAL_PATH = os.path.join("data", "motion", "capital_ledger.json")


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


class CapitalVector(BaseModel):
    """Seven-dimensional capital state / delta vector."""
    technical: float = Field(default=0.0, description="Technical depth, systems architecture, code artifacts.")
    financial: float = Field(default=0.0, description="Financial assets, cash flow, compensation, runway.")
    social: float = Field(default=0.0, description="Network depth, mentor trust, peer relationships.")
    reputational: float = Field(default=0.0, description="External prestige, endorsements, visibility, citations.")
    knowledge: float = Field(default=0.0, description="Mental models, research depth, domain heuristics.")
    execution: float = Field(default=0.0, description="Speed to ship, focus stamina, friction reduction.")
    health: float = Field(default=0.0, description="Cognitive vitality, sleep quality, physical sustainability.")

    def __add__(self, other: "CapitalVector") -> "CapitalVector":
        return CapitalVector(
            technical=round(self.technical + other.technical, 3),
            financial=round(self.financial + other.financial, 3),
            social=round(self.social + other.social, 3),
            reputational=round(self.reputational + other.reputational, 3),
            knowledge=round(self.knowledge + other.knowledge, 3),
            execution=round(self.execution + other.execution, 3),
            health=round(self.health + other.health, 3),
        )

    def __sub__(self, other: "CapitalVector") -> "CapitalVector":
        return CapitalVector(
            technical=round(self.technical - other.technical, 3),
            financial=round(self.financial - other.financial, 3),
            social=round(self.social - other.social, 3),
            reputational=round(self.reputational - other.reputational, 3),
            knowledge=round(self.knowledge - other.knowledge, 3),
            execution=round(self.execution - other.execution, 3),
            health=round(self.health - other.health, 3),
        )

    def __mul__(self, scalar: float) -> "CapitalVector":
        return CapitalVector(
            technical=round(self.technical * scalar, 3),
            financial=round(self.financial * scalar, 3),
            social=round(self.social * scalar, 3),
            reputational=round(self.reputational * scalar, 3),
            knowledge=round(self.knowledge * scalar, 3),
            execution=round(self.execution * scalar, 3),
            health=round(self.health * scalar, 3),
        )

    def magnitude(self) -> float:
        """Calculate Euclidean magnitude of total capital delta."""
        return math.sqrt(
            self.technical**2 +
            self.financial**2 +
            self.social**2 +
            self.reputational**2 +
            self.knowledge**2 +
            self.execution**2 +
            self.health**2
        )

    def total_units(self) -> float:
        """Sum of all positive capital gains minus health/stamina drains."""
        return (
            self.technical + self.financial + self.social +
            self.reputational + self.knowledge + self.execution + self.health
        )

    def to_formatted_string(self) -> str:
        """Format capital vector into clean human-readable badges."""
        parts = []
        fields = [
            ("Technical", self.technical),
            ("Financial", self.financial),
            ("Social", self.social),
            ("Reputation", self.reputational),
            ("Knowledge", self.knowledge),
            ("Execution", self.execution),
            ("Health", self.health),
        ]
        for name, val in fields:
            if val != 0.0:
                sign = "+" if val > 0 else ""
                parts.append(f"{name} {sign}{val:.1f}")
        return ", ".join(parts) if parts else "Neutral (0.0)"


class CapitalTransaction(BaseModel):
    """Atomic ledger entry recording a capital reallocation or yield event."""
    id: str = Field(..., description="Unique transaction ID (e.g. ctx_20260827_001).")
    timestamp: str = Field(default_factory=utc_now_iso, description="ISO timestamp.")
    activity_type: str = Field(..., description="Activity domain (e.g. 'LeetCode', 'Ocean Architecture', 'Lab Research').")
    description: str = Field(..., description="Factual description of the event.")
    delta: CapitalVector = Field(..., description="Capital shift produced by this event.")
    rationale: str = Field(default="", description="Why this capital delta occurred.")
    source_event_id: Optional[str] = Field(default=None, description="Linked Notion page ID or raw evidence ID.")


class CapitalLedgerState(BaseModel):
    """Persistent state containing aggregate capital balances and transaction ledger."""
    balances: CapitalVector = Field(
        default_factory=lambda: CapitalVector(
            technical=100.0,
            financial=50.0,
            social=60.0,
            reputational=65.0,
            knowledge=80.0,
            execution=75.0,
            health=85.0,
        ),
        description="Current estimated capital reserves / index.",
    )
    transactions: List[CapitalTransaction] = Field(default_factory=list, description="Historical transaction logs.")
    last_updated: str = Field(default_factory=utc_now_iso, description="Timestamp.")


class CapitalLedgerEngine:
    """Manages the persistent Multi-Capital Ledger and transaction engine."""

    def __init__(self, ledger_path: str = DEFAULT_CAPITAL_PATH):
        self.ledger_path = ledger_path
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        """Initialize default ledger if not present."""
        os.makedirs(os.path.dirname(os.path.abspath(self.ledger_path)), exist_ok=True)
        if not os.path.exists(self.ledger_path):
            initial_state = CapitalLedgerState()
            self._write_atomic(initial_state)

    def _write_atomic(self, state: CapitalLedgerState) -> None:
        """Write ledger JSON atomically."""
        dir_name = os.path.dirname(os.path.abspath(self.ledger_path))
        os.makedirs(dir_name, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, encoding="utf-8") as tf:
            json.dump(state.model_dump(), tf, indent=2)
            temp_name = tf.name
        shutil.move(temp_name, self.ledger_path)

    def load_state(self) -> CapitalLedgerState:
        """Load current capital ledger state."""
        if not os.path.exists(self.ledger_path):
            self._ensure_initialized()
        try:
            with open(self.ledger_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return CapitalLedgerState(**data)
        except Exception as err:
            logger.error("Failed to load capital ledger from %s: %s. Returning default.", self.ledger_path, err)
            return CapitalLedgerState()

    def record_transaction(
        self,
        activity_type: str,
        description: str,
        delta: CapitalVector,
        rationale: str = "",
        source_event_id: Optional[str] = None,
    ) -> CapitalTransaction:
        """Record an atomic capital event and update capital balances."""
        state = self.load_state()
        tx_id = f"ctx_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}_{len(state.transactions)+1}"
        tx = CapitalTransaction(
            id=tx_id,
            timestamp=utc_now_iso(),
            activity_type=activity_type,
            description=description,
            delta=delta,
            rationale=rationale,
            source_event_id=source_event_id,
        )

        state.transactions.append(tx)
        state.balances = state.balances + delta
        state.last_updated = utc_now_iso()

        self._write_atomic(state)
        logger.info("Capital transaction %s logged [%s]: %s", tx_id, activity_type, delta.to_formatted_string())
        return tx

    def calculate_velocity(self, window_days: int = 7, reference_date: Optional[str] = None) -> CapitalVector:
        """Calculate net capital delta accumulated within a specific time window."""
        state = self.load_state()
        if not reference_date:
            ref_dt = datetime.now(timezone.utc)
        else:
            ref_dt = datetime.strptime(reference_date[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)

        start_dt = ref_dt - timedelta(days=window_days)
        net_vector = CapitalVector()

        for tx in state.transactions:
            try:
                tx_dt = datetime.fromisoformat(tx.timestamp)
                if start_dt <= tx_dt <= ref_dt:
                    net_vector = net_vector + tx.delta
            except Exception:
                continue

        return net_vector

    def estimate_activity_delta(self, activity_name: str, duration_hours: float = 1.0) -> CapitalVector:
        """Heuristic engine mapping activity types to expected capital deltas."""
        act = activity_name.lower()
        if "professor" in act or "lab" in act or "advisor" in act or "research" in act:
            return CapitalVector(
                social=round(1.5 * duration_hours, 2),
                reputational=round(1.2 * duration_hours, 2),
                knowledge=round(1.0 * duration_hours, 2),
                health=round(-0.2 * duration_hours, 2),
            )
        elif "leetcode" in act or "algorithm" in act:
            return CapitalVector(
                technical=round(1.5 * duration_hours, 2),
                execution=round(0.5 * duration_hours, 2),
                health=round(-0.2 * duration_hours, 2),
            )
        elif "ocean" in act or "system" in act or "architecture" in act:
            return CapitalVector(
                technical=round(2.0 * duration_hours, 2),
                reputational=round(0.8 * duration_hours, 2),
                execution=round(1.0 * duration_hours, 2),
                health=round(-0.3 * duration_hours, 2),
            )
        elif "workout" in act or "gym" in act or "sleep" in act or "rest" in act:
            return CapitalVector(
                health=round(3.0 * duration_hours, 2),
                execution=round(0.5 * duration_hours, 2),
            )
        elif "networking" in act or "coffee" in act or "dinner" in act or "meet" in act:
            return CapitalVector(
                social=round(2.0 * duration_hours, 2),
                reputational=round(0.8 * duration_hours, 2),
            )
        elif "finance" in act or "budget" in act or "expense" in act:
            return CapitalVector(
                financial=round(1.0 * duration_hours, 2),
                execution=round(0.5 * duration_hours, 2),
            )
        else:
            return CapitalVector(
                execution=round(0.5 * duration_hours, 2),
                knowledge=round(0.5 * duration_hours, 2),
            )


capital_ledger_engine = CapitalLedgerEngine()
