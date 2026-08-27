"""Investment Advisor Mind for Ocean Executive Staff.

Views every decision, project, and opportunity as a capital allocation problem.
Analyzes expected returns and explicit opportunity costs across the 7 capital dimensions:
(Technical, Financial, Social, Reputational, Knowledge, Execution, Health).
"""

import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.core.capital import CapitalVector, capital_ledger_engine
from app.core.constitution import StrategicConstitution, constitution_engine
from app.core.portfolio import StrategicPortfolio, portfolio_engine

logger = logging.getLogger("notion-assistant.executive.investment_advisor")


class InvestmentEvaluation(BaseModel):
    """Investment Advisor evaluation of a proposal or dilemma."""
    proposal: str
    expected_capital_gain: CapitalVector
    opportunity_cost_summary: str
    forgone_alternatives: List[str] = Field(default_factory=list)
    capital_roi_tier: str = Field(default="HIGH", description="HIGH, MODERATE, LOW, NEGATIVE")
    asymmetric_upside_present: bool = False
    verdict: str = Field(..., description="Investment advisor recommendation.")
    detailed_rationale: str = Field(default="")


class InvestmentAdvisor:
    """Specialized executive mind focused on capital allocation and opportunity cost."""

    def __init__(self):
        self.constitution_engine = constitution_engine
        self.portfolio_engine = portfolio_engine
        self.capital_engine = capital_ledger_engine

    def evaluate_proposal(
        self,
        proposal: str,
        portfolio: Optional[StrategicPortfolio] = None,
        constitution: Optional[StrategicConstitution] = None,
    ) -> InvestmentEvaluation:
        """Evaluate proposal through the strict lens of Capital Allocation and Opportunity Cost."""
        portfolio = portfolio or self.portfolio_engine.load_portfolio()
        constitution = constitution or self.constitution_engine.load_constitution()

        proposal_lower = proposal.lower()

        # 1. Estimate capital deltas
        estimated_delta = self.capital_engine.estimate_activity_delta(proposal, duration_hours=10.0)

        # 2. Check for asymmetric upside keywords
        asymmetric_keywords = constitution.opportunity_framework.get("high_leverage_categories", [])
        is_asymmetric = any(k in proposal_lower for k in asymmetric_keywords) or "internship" in proposal_lower or "research" in proposal_lower or "found" in proposal_lower

        # 3. Identify opportunity costs against active portfolio
        primary_pos = portfolio.positions[0] if portfolio.positions else None
        opp_cost = f"Opportunity Cost: Allocating 10+ hours here directly borrows focus from '{primary_pos.name if primary_pos else 'Core Engineering'}', delaying primary milestone completion."

        forgone = [
            f"Dedicated progress on {portfolio.positions[0].name}" if portfolio.positions else "Core Ocean Architecture",
            "Algorithmic problem-solving cadence (LeetCode)",
            "Deep distributed systems academic mastery",
        ]

        if is_asymmetric:
            roi_tier = "HIGH"
            verdict = "ALLOCATE (High Asymmetric Upside): The expected reputational and social leverage justifies diverting temporary execution bandwidth."
            rationale = "Meets the Constitution's Opportunity Framework: Asymmetric upside opportunities warrant disproportionate capital allocation."
        elif "coursework" in proposal_lower or "homework" in proposal_lower or "assignment" in proposal_lower:
            roi_tier = "MODERATE"
            verdict = "CAP INVESTMENT (Diminishing Returns): Meet high-standard baseline requirements efficiently, but avoid over-investing low-return perfectionism hours."
            rationale = "Academic grades matter as credibility credentials, but marginal hours spent polishing routine assignments yield zero additional market value."
        else:
            roi_tier = "MODERATE"
            verdict = "CONDITIONAL ALLOCATION: Proceed only if clear milestone completion is achieved in < 2 weeks with minimal cognitive context switching."
            rationale = "Maintain strict discipline to avoid fragmenting attention across non-critical portfolio positions."

        return InvestmentEvaluation(
            proposal=proposal,
            expected_capital_gain=estimated_delta,
            opportunity_cost_summary=opp_cost,
            forgone_alternatives=forgone,
            capital_roi_tier=roi_tier,
            asymmetric_upside_present=is_asymmetric,
            verdict=verdict,
            detailed_rationale=rationale,
        )


investment_advisor = InvestmentAdvisor()
