"""Devil's Advocate Mind for Ocean Executive Staff.

The dedicated internal red-team engine.
Forces examination of disconfirming evidence, uncovers blind spots, and performs
ruthless 6-month pre-mortem failure mode analysis ("Here's why this could be a terrible decision").
"""

import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.core.constitution import StrategicConstitution, constitution_engine
from app.core.portfolio import StrategicPortfolio, portfolio_engine

logger = logging.getLogger("notion-assistant.executive.devils_advocate")


class DevilsAdvocateEvaluation(BaseModel):
    """Devil's Advocate evaluation surfacing failure modes and disconfirming evidence."""
    proposal: str
    red_team_verdict: str = Field(..., description="Uncompromising red-team warning/verdict.")
    pre_mortem_failure_scenarios: List[str] = Field(default_factory=list, description="Plausible 6-month failure modes.")
    hidden_fragilities: List[str] = Field(default_factory=list, description="Fragile dependencies or unexamined assumptions.")
    disconfirming_evidence_points: List[str] = Field(default_factory=list, description="Reasons why this might NOT work.")
    required_mitigations: List[str] = Field(default_factory=list, description="Mandatory risk mitigations if proceeding.")


class DevilsAdvocate:
    """Specialized executive mind focused on disconfirming evidence and pre-mortems."""

    def __init__(self):
        self.constitution_engine = constitution_engine
        self.portfolio_engine = portfolio_engine

    def red_team_proposal(
        self,
        proposal: str,
        portfolio: Optional[StrategicPortfolio] = None,
        constitution: Optional[StrategicConstitution] = None,
    ) -> DevilsAdvocateEvaluation:
        """Analyze proposal through relentless pre-mortem failure analysis."""
        portfolio = portfolio or self.portfolio_engine.load_portfolio()
        constitution = constitution or self.constitution_engine.load_constitution()

        proposal_lower = proposal.lower()

        # 1. 6-Month Pre-Mortem Scenarios
        premortems = [
            f"Scenario A (Context Thrash): 6 months from now, '{proposal[:35]}' stalled after 40 hours because switching between this and coursework drained all deep momentum.",
            f"Scenario B (Sunk Cost Trap): Progress on '{proposal[:35]}' yielded only incremental results, but emotional attachment prevented cutting losses early.",
            f"Scenario C (Displaced Flagship): While finishing this, Ocean development was delayed, causing you to enter the hiring/recruiting cycle without a killer artifact.",
        ]

        # 2. Hidden Fragilities
        fragilities = [
            "Assumes external collaborators, faculty, or platforms will respond with high velocity without friction.",
            "Assumes cognitive energy is elastic and can stretch without sacrificing sleep or LeetCode consistency.",
            "Lacks an unambiguous, quantitative stop-condition if traction isn't demonstrated within 14 days.",
        ]

        # 3. Disconfirming Evidence
        disconfirming = [
            "Historical pattern: Taking on secondary 'side-explorations' has repeatedly reduced focus on the primary flagship artifact.",
            "Prestige bias: Is this being chosen because it sounds impressive on paper or because it genuinely maximizes market value?",
        ]

        # 4. Mandatory Mitigations
        mitigations = [
            "Enforce a strict 14-day time-box (max 15 total hours). If no working proof-of-concept exists, immediately abort.",
            f"Maintain non-negotiable minimum 10h/week dedicated strictly to '{portfolio.positions[0].name if portfolio.positions else 'Ocean'}'.",
        ]

        verdict = f"RED TEAM WARNING: High risk of context fragmentation and delayed primary portfolio delivery unless hard time-boxes are enforced."

        return DevilsAdvocateEvaluation(
            proposal=proposal,
            red_team_verdict=verdict,
            pre_mortem_failure_scenarios=premortems,
            hidden_fragilities=fragilities,
            disconfirming_evidence_points=disconfirming,
            required_mitigations=mitigations,
        )


devils_advocate = DevilsAdvocate()
