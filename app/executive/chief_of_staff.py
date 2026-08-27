"""Chief of Staff Orchestrator for Ocean Executive Staff.

The central orchestrator of Ocean's executive intelligence suite.
Convenes and synthesizes deliberations across the 4 specialized minds:
1. Investment Advisor (Capital allocation & opportunity cost)
2. Executive Coach (Socratic inquiry, accountability & intent)
3. Operations Manager (Execution mechanics & scheduling)
4. Devil's Advocate (Red-team pre-mortems & disconfirming evidence)
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
import uuid

from app.core.capital import CapitalLedgerEngine, capital_ledger_engine
from app.core.constitution import StrategicConstitution, constitution_engine
from app.core.portfolio import StrategicPortfolio, portfolio_engine
from app.executive.coach import ExecutiveCoach, executive_coach
from app.executive.council import ExecutiveCouncilDeliberation, ExecutiveCouncilFormatter
from app.executive.devils_advocate import DevilsAdvocate, devils_advocate
from app.executive.investment_advisor import InvestmentAdvisor, investment_advisor
from app.executive.operations_manager import OperationsManager, operations_manager

logger = logging.getLogger("notion-assistant.executive.chief_of_staff")


class ChiefOfStaff:
    """Central orchestrator convening the 4-Mind Executive Staff."""

    def __init__(
        self,
        advisor: Optional[InvestmentAdvisor] = None,
        coach: Optional[ExecutiveCoach] = None,
        ops: Optional[OperationsManager] = None,
        red_team: Optional[DevilsAdvocate] = None,
    ):
        self.advisor = advisor or investment_advisor
        self.coach = coach or executive_coach
        self.ops = ops or operations_manager
        self.red_team = red_team or devils_advocate
        self.constitution_engine = constitution_engine
        self.portfolio_engine = portfolio_engine
        self.capital_engine = capital_ledger_engine

    def deliberate(self, inquiry: str) -> ExecutiveCouncilDeliberation:
        """Convene the 4 executive minds to evaluate a strategic proposal or dilemma."""
        delib_id = f"dlb_{datetime.now(timezone.utc).strftime('%Y%m%d')}_{uuid.uuid4().hex[:6]}"
        portfolio = self.portfolio_engine.load_portfolio()
        constitution = self.constitution_engine.load_constitution()

        logger.info("Chief of Staff convening Executive Staff for inquiry: '%s'", inquiry[:60])

        # 1. Gather independent perspectives from the 4 minds
        inv_eval = self.advisor.evaluate_proposal(inquiry, portfolio=portfolio, constitution=constitution)
        da_eval = self.red_team.red_team_proposal(inquiry, portfolio=portfolio, constitution=constitution)
        coach_eval = self.coach.evaluate_proposal(inquiry, portfolio=portfolio, constitution=constitution)
        ops_eval = self.ops.evaluate_feasibility(inquiry, portfolio=portfolio)

        # 2. Synthesize unified verdict based on the Strategic Constitution's Decision Hierarchy
        # Hierarchy: Long-term leverage > Reputation > Wealth > Skill > Network > Short-term rewards
        if inv_eval.asymmetric_upside_present:
            verdict = (
                f"STRATEGIC GREEN LIGHT (Conditional on Hard Mitigations): This opportunity offers asymmetric "
                f"reputational/social leverage. Allocate capped {ops_eval.estimated_weekly_hours_required:.1f}h/week with a mandatory 14-day stop-gate."
            )
        elif da_eval.required_mitigations and len(da_eval.disconfirming_evidence_points) > 1:
            verdict = (
                f"PROCEED WITH CAUTION / CAP DURATION: The potential for context fragmentation is high. "
                f"Do NOT sacrifice core momentum on '{portfolio.positions[0].name if portfolio.positions else 'Ocean'}'. Enforce strict 14-day time-box."
            )
        else:
            verdict = (
                f"CONDITIONAL EXECUTION: Feasible to execute within {ops_eval.estimated_weekly_hours_required:.1f}h. "
                f"Ensure primary portfolio milestones remain on track."
            )

        # 3. Formulate concrete actionable directives
        directives = [
            f"**Cap Allocation:** Restrict effort to {ops_eval.estimated_weekly_hours_required:.1f}h/week across 2 dedicated focus blocks.",
            f"**Mitigate Fragility:** {da_eval.required_mitigations[0] if da_eval.required_mitigations else 'Define explicit stop-condition.'}",
            f"**Verify Capital Compounding:** {coach_eval.actionable_directive}",
        ]

        deliberation = ExecutiveCouncilDeliberation(
            id=delib_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            inquiry=inquiry,
            investment_eval=inv_eval,
            coach_eval=coach_eval,
            operations_eval=ops_eval,
            devils_advocate_eval=da_eval,
            unified_verdict=verdict,
            actionable_directives=directives,
        )

        deliberation.formatted_markdown = ExecutiveCouncilFormatter.format_deliberation(deliberation)
        return deliberation


chief_of_staff = ChiefOfStaff()
