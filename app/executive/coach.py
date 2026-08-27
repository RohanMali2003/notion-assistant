"""Executive Coach Mind for Ocean Executive Staff.

Specializes in Socratic inquiry, accountability, motivation deconstruction, and habit calibration.
Enforces the 6 Core Reflection Questions and protects against ego/vanity traps and burnout.
"""

import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.core.constitution import StrategicConstitution, constitution_engine
from app.core.portfolio import StrategicPortfolio, portfolio_engine

logger = logging.getLogger("notion-assistant.executive.coach")


class CoachEvaluation(BaseModel):
    """Executive Coach evaluation of a proposal, dilemma, or review cycle."""
    proposal: str
    underlying_intent: str
    socratic_challenges: List[str] = Field(default_factory=list)
    guardrail_warnings: List[str] = Field(default_factory=list)
    accountability_verdict: str
    actionable_directive: str


class ExecutiveCoach:
    """Specialized executive mind focused on alignment, intent, and accountability."""

    def __init__(self):
        self.constitution_engine = constitution_engine
        self.portfolio_engine = portfolio_engine

    def evaluate_proposal(
        self,
        proposal: str,
        portfolio: Optional[StrategicPortfolio] = None,
        constitution: Optional[StrategicConstitution] = None,
    ) -> CoachEvaluation:
        """Evaluate proposal through Socratic inquiry and constitutional guardrails."""
        constitution = constitution or self.constitution_engine.load_constitution()
        portfolio = portfolio or self.portfolio_engine.load_portfolio()

        proposal_lower = proposal.lower()

        # Guardrail checks
        guardrail_warnings = []
        if "both" in proposal_lower or "all" in proposal_lower or "parallel" in proposal_lower or "extra" in proposal_lower:
            guardrail_warnings.append("⚠️ Overcommitment Alert: Attempting to run multiple heavy initiatives concurrently destroys deep flow.")
        if "prestige" in proposal_lower or "title" in proposal_lower or "resume" in proposal_lower:
            guardrail_warnings.append("⚠️ Vanity Trap Alert: Distinguish between real technical/market leverage and empty vanity metrics.")
        if "more hours" in proposal_lower or "all nighter" in proposal_lower or "grind" in proposal_lower:
            guardrail_warnings.append("⚠️ Cognitive Stamina Alert: High intensity is good; degrading sleep sustainability causes catastrophic multi-week crashes.")

        # Socratic questions
        challenges = [
            f"Why this specific move right now? Does this increase your market value 10x more than focusing entirely on '{portfolio.positions[0].name if portfolio.positions else 'Core Artifact'}'?",
            "What is the honest emotional motivation behind this: true long-term leverage, or the comfort of a structured checklist?",
            f"Constitutional Test: {constitution.long_term_principle}",
        ]

        intent = "Exploration of strategic leverage vs. tactical distraction."

        verdict = "HOLD ACCOUNTABLE: Demand clear stop-conditions and an explicit 14-day milestone review before committing."
        directive = "Define the single measurable artifact that proves this created exceptional value within 2 weeks."

        return CoachEvaluation(
            proposal=proposal,
            underlying_intent=intent,
            socratic_challenges=challenges,
            guardrail_warnings=guardrail_warnings,
            accountability_verdict=verdict,
            actionable_directive=directive,
        )

    def run_weekly_coaching_synthesis(
        self,
        wins: List[str],
        stalls: List[str],
        hours_logged: float,
    ) -> Dict[str, Any]:
        """Synthesize weekly reflection against the 6 Core Constitutional Questions."""
        constitution = self.constitution_engine.load_constitution()
        questions = constitution.weekly_evaluation_questions

        return {
            "coaching_summary": f"Reviewed weekly execution ({hours_logged:.1f}h focus logged across active portfolio).",
            "evaluation_responses": [
                {"question": questions[0], "reflection": f"Major technical progress across {len(wins)} completed milestones." if wins else "Need tighter focus on high-yield artifacts."},
                {"question": questions[1], "reflection": "Compounding systems engineering competence and codebase delivery."},
                {"question": questions[2], "reflection": "Identified potential faculty collaborations and open-source distribution avenues."},
                {"question": questions[3], "reflection": wins[0] if wins else "Core architecture deep-work blocks."},
                {"question": questions[4], "reflection": stalls[0] if stalls else "Low-yield administrative context switching."},
                {"question": questions[5], "reflection": "If repeated 50x, would produce an elite, extraordinarily capable AI systems builder with deep artifacts."},
            ],
            "directive": "Protect morning 3-hour deep work blocks for primary portfolio positions.",
        }


executive_coach = ExecutiveCoach()
