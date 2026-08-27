"""Strategic Portfolio Engine for Ocean.

Replaces linear trajectory tracking with a Berkshire-style Strategic Asset Portfolio.
Tracks discrete portfolio positions (Ocean, UMass MS, Career, Health, Network) with:
- Target vs. Actual Asset Allocations (% focus/time)
- Expected Capital Return
- Downside Risk Profile
- Momentum & Confidence Scores
- Associated Strategic Initiatives & Milestones
"""

from datetime import datetime, timezone
import json
import logging
import os
import shutil
import tempfile
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("notion-assistant.core.portfolio")

DEFAULT_PORTFOLIO_PATH = os.path.join("data", "motion", "portfolio.json")


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


class PortfolioPosition(BaseModel):
    """An asset position within the user's Strategic Portfolio."""
    id: str = Field(..., description="Unique position identifier (e.g. 'pos_ocean_systems').")
    name: str = Field(..., description="Position name.")
    category: str = Field(default="Engineering", description="Category: Engineering, Academic, Career, Health, Network, Finance.")
    description: str = Field(default="", description="Strategic purpose and role in capital accumulation.")
    target_allocation_pct: float = Field(default=20.0, description="Target allocation percentage of weekly time/energy (0-100).")
    current_allocation_pct: float = Field(default=20.0, description="Actual observed allocation percentage.")
    expected_return: str = Field(default="", description="Expected return across capital dimensions.")
    downside_risk: str = Field(default="", description="Primary risk and downside scenario.")
    momentum: str = Field(default="MODERATE", description="HIGH, MODERATE, STALLED, or REGRESSING.")
    capital_focus: List[str] = Field(default_factory=list, description="Primary capital dimensions yielded.")
    active_initiatives: List[str] = Field(default_factory=list, description="Active initiative IDs under this position.")
    confidence_score: float = Field(default=0.85, description="Historical execution confidence (0.0 to 1.0).")
    status: str = Field(default="ACTIVE", description="ACTIVE, PAUSED, or ARCHIVED.")
    updated_at: str = Field(default_factory=utc_now_iso, description="Timestamp of last update.")


class StrategicPortfolio(BaseModel):
    """Tier 2 Strategic Portfolio: Medium-term asset allocations and holdings."""
    current_phase: str = Field(
        default="Asset Accumulation (UMass MS Launch Platform)",
        description="Current strategic life phase.",
    )
    positions: List[PortfolioPosition] = Field(
        default_factory=lambda: [
            PortfolioPosition(
                id="pos_ocean",
                name="Ocean Autonomous Systems Engineering",
                category="Engineering",
                description="Flagship AI systems engineering artifact demonstrating architectural maturity, autonomous reasoning, and product thinking.",
                target_allocation_pct=35.0,
                current_allocation_pct=35.0,
                expected_return="High Technical, Reputational, and Execution Capital compounding.",
                downside_risk="Over-engineering non-core features instead of shipping high-leverage agent runtime.",
                momentum="HIGH",
                capital_focus=["technical", "reputational", "execution"],
                active_initiatives=["Ocean Architecture Redesign", "Executive Staff Multi-Mind Runtime"],
                confidence_score=0.9,
            ),
            PortfolioPosition(
                id="pos_umass_academic",
                name="UMass MS & Systems Depth",
                category="Academic",
                description="Graduate coursework, distributed systems mastery, and faculty research alignment.",
                target_allocation_pct=25.0,
                current_allocation_pct=25.0,
                expected_return="High Knowledge and Technical Capital; department prominence and top faculty relationships.",
                downside_risk="Spending excessive time on low-return assignments rather than core distributed systems depth.",
                momentum="MODERATE",
                capital_focus=["knowledge", "technical", "social"],
                active_initiatives=["Distributed Systems Mastery", "Coursework Velocity"],
                confidence_score=0.85,
            ),
            PortfolioPosition(
                id="pos_career_recruiting",
                name="Career Leverage & Asymmetric Opportunities",
                category="Career",
                description="Algorithm problem solving, portfolio artifact distribution, and elite recruiting pipeline.",
                target_allocation_pct=20.0,
                current_allocation_pct=20.0,
                expected_return="High Market Value, Financial Runway, and Career Optionality.",
                downside_risk="Under-preparing for algorithmic problem solving or relying solely on passive applications.",
                momentum="HIGH",
                capital_focus=["financial", "reputational", "technical"],
                active_initiatives=["Daily LeetCode Rhythm", "Portfolio Publishing"],
                confidence_score=0.85,
            ),
            PortfolioPosition(
                id="pos_health_energy",
                name="Cognitive Stamina & Health",
                category="Health",
                description="Deep restorative sleep, physical fitness, and sustainable non-burnout energy rhythms.",
                target_allocation_pct=10.0,
                current_allocation_pct=10.0,
                expected_return="Protects foundational cognitive clarity and eliminates multi-week burnout crashes.",
                downside_risk="Sacrificing sleep to chase short-term linear task output.",
                momentum="HIGH",
                capital_focus=["health", "execution"],
                active_initiatives=["Sleep Consistency", "Decompression Buffer"],
                confidence_score=0.95,
            ),
            PortfolioPosition(
                id="pos_network_mentorship",
                name="High-Leverage Network & Mentorship",
                category="Network",
                description="Forming deep relationships with elite professors, ambitious peers, founders, and researchers.",
                target_allocation_pct=10.0,
                current_allocation_pct=10.0,
                expected_return="High Social Capital and non-linear asymmetric opportunities.",
                downside_risk="Failing to actively reach out and nurture high-value collaborations.",
                momentum="MODERATE",
                capital_focus=["social", "reputational"],
                active_initiatives=["Faculty Office Hours", "Peer Builder Sprints"],
                confidence_score=0.8,
            ),
        ],
        description="Active portfolio holdings.",
    )
    current_risks: List[str] = Field(
        default_factory=lambda: [
            "Context fragmentation across too many secondary tasks.",
            "Cognitive fatigue risk during high-intensity academic project sprints.",
        ],
        description="Active strategic risks across the portfolio.",
    )
    current_opportunities: List[str] = Field(
        default_factory=lambda: [
            "Ocean Executive Staff demonstration establishing technical authority.",
            "High-trust research collaboration with faculty in distributed AI infra.",
        ],
        description="High-leverage asymmetric opportunities available.",
    )
    updated_at: str = Field(default_factory=utc_now_iso, description="Timestamp.")


class PortfolioEngine:
    """Manager and analytical engine for the Strategic Portfolio."""

    def __init__(self, portfolio_path: str = DEFAULT_PORTFOLIO_PATH):
        self.portfolio_path = portfolio_path
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        """Initialize default portfolio if not present."""
        os.makedirs(os.path.dirname(os.path.abspath(self.portfolio_path)), exist_ok=True)
        if not os.path.exists(self.portfolio_path):
            initial_portfolio = StrategicPortfolio()
            self._write_atomic(initial_portfolio)

    def _write_atomic(self, portfolio: StrategicPortfolio) -> None:
        """Write portfolio JSON atomically."""
        dir_name = os.path.dirname(os.path.abspath(self.portfolio_path))
        os.makedirs(dir_name, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, encoding="utf-8") as tf:
            json.dump(portfolio.model_dump(), tf, indent=2)
            temp_name = tf.name
        shutil.move(temp_name, self.portfolio_path)

    def load_portfolio(self) -> StrategicPortfolio:
        """Load active Strategic Portfolio."""
        if not os.path.exists(self.portfolio_path):
            self._ensure_initialized()
        try:
            with open(self.portfolio_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return StrategicPortfolio(**data)
        except Exception as err:
            logger.error("Failed to load portfolio from %s: %s. Returning default.", self.portfolio_path, err)
            return StrategicPortfolio()

    def save_portfolio(self, portfolio: StrategicPortfolio) -> StrategicPortfolio:
        """Persist updated Strategic Portfolio."""
        portfolio.updated_at = utc_now_iso()
        self._write_atomic(portfolio)
        logger.info("Strategic Portfolio persisted successfully.")
        return portfolio

    def update_position(
        self,
        position_id: str,
        target_allocation_pct: Optional[float] = None,
        momentum: Optional[str] = None,
        expected_return: Optional[str] = None,
        downside_risk: Optional[str] = None,
    ) -> Optional[PortfolioPosition]:
        """Update specific attributes of a portfolio position."""
        portfolio = self.load_portfolio()
        target_pos = next((p for p in portfolio.positions if p.id == position_id), None)
        if not target_pos:
            return None

        if target_allocation_pct is not None:
            target_pos.target_allocation_pct = target_allocation_pct
        if momentum is not None:
            target_pos.momentum = momentum
        if expected_return is not None:
            target_pos.expected_return = expected_return
        if downside_risk is not None:
            target_pos.downside_risk = downside_risk

        target_pos.updated_at = utc_now_iso()
        self.save_portfolio(portfolio)
        return target_pos

    def evaluate_allocation_drift(self, actual_hours_by_position: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate delta between target asset allocations and actual logged hours."""
        portfolio = self.load_portfolio()
        total_hours = sum(actual_hours_by_position.values())
        if total_hours <= 0:
            return {
                "total_hours": 0.0,
                "drift_detected": False,
                "allocations": {},
            }

        allocations = {}
        drift_alerts = []

        for pos in portfolio.positions:
            actual_h = actual_hours_by_position.get(pos.id, actual_hours_by_position.get(pos.name, 0.0))
            actual_pct = (actual_h / total_hours) * 100.0
            pos.current_allocation_pct = round(actual_pct, 1)

            delta = actual_pct - pos.target_allocation_pct
            allocations[pos.id] = {
                "name": pos.name,
                "target_pct": pos.target_allocation_pct,
                "actual_pct": pos.current_allocation_pct,
                "delta_pct": round(delta, 1),
                "actual_hours": round(actual_h, 1),
            }

            if delta <= -10.0:
                drift_alerts.append(f"Under-allocated in '{pos.name}' ({actual_pct:.1f}% vs. target {pos.target_allocation_pct:.1f}%)")
            elif delta >= 15.0:
                drift_alerts.append(f"Over-allocated in '{pos.name}' ({actual_pct:.1f}% vs. target {pos.target_allocation_pct:.1f}%)")

        self.save_portfolio(portfolio)
        return {
            "total_hours": round(total_hours, 1),
            "allocations": allocations,
            "drift_alerts": drift_alerts,
            "drift_detected": len(drift_alerts) > 0,
        }


portfolio_engine = PortfolioEngine()
