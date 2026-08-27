"""Executive Council Deliberation Model and Formatter.

Encapsulates the multi-mind synthesis produced by the Chief of Staff orchestrating
Investment Advisor, Executive Coach, Operations Manager, and Devil's Advocate.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.executive.coach import CoachEvaluation
from app.executive.devils_advocate import DevilsAdvocateEvaluation
from app.executive.investment_advisor import InvestmentEvaluation
from app.executive.operations_manager import OperationsEvaluation

logger = logging.getLogger("notion-assistant.executive.council")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ExecutiveCouncilDeliberation(BaseModel):
    """Unified synthesis of the 4-Mind Executive Staff."""
    id: str = Field(..., description="Unique deliberation ID.")
    timestamp: str = Field(default_factory=utc_now_iso, description="ISO timestamp.")
    inquiry: str = Field(..., description="Strategic dilemma or proposal analyzed.")
    investment_eval: InvestmentEvaluation
    coach_eval: CoachEvaluation
    operations_eval: OperationsEvaluation
    devils_advocate_eval: DevilsAdvocateEvaluation
    unified_verdict: str = Field(..., description="Chief of Staff definitive verdict.")
    actionable_directives: List[str] = Field(default_factory=list)
    formatted_markdown: str = Field(default="", description="Rendered markdown representation.")


class ExecutiveCouncilFormatter:
    """Renders ExecutiveCouncilDeliberation into clean, authoritative markdown."""

    @staticmethod
    def format_deliberation(deliberation: ExecutiveCouncilDeliberation) -> str:
        inv = deliberation.investment_eval
        coach = deliberation.coach_eval
        ops = deliberation.operations_eval
        da = deliberation.devils_advocate_eval

        lines = [
            f"# 🏛️ Executive Staff Council Deliberation",
            f"**Proposal / Dilemma:** *\"{deliberation.inquiry}\"*\n",
            f"### ⚖️ Chief of Staff Unified Verdict",
            f"> **{deliberation.unified_verdict}**\n",
            f"---",
            f"## 1. 📈 Investment Advisor (Capital & Opportunity Cost)",
            f"- **Expected Capital Gain:** `{inv.expected_capital_gain.to_formatted_string()}`",
            f"- **Capital ROI Tier:** `{inv.capital_roi_tier}` (Asymmetric Upside: {'✅ Yes' if inv.asymmetric_upside_present else '❌ No'})",
            f"- **Opportunity Cost:** {inv.opportunity_cost_summary}",
            f"- **Advisor Verdict:** *{inv.verdict}*",
            f"\n## 2. 🥊 Devil's Advocate (Red Team & Pre-Mortem)",
            f"- **Red Team Assessment:** *{da.red_team_verdict}*",
            f"- **6-Month Pre-Mortem Failure Modes:**",
        ]

        for pm in da.pre_mortem_failure_scenarios:
            lines.append(f"  - ⚠️ {pm}")

        if da.required_mitigations:
            lines.append(f"- **Mandatory Mitigations:**")
            for m in da.required_mitigations:
                lines.append(f"  - 🛡️ {m}")

        lines.extend([
            f"\n## 3. 🎯 Executive Coach (Intent & Socratic Challenge)",
            f"- **Accountability Verdict:** *{coach.accountability_verdict}*",
            f"- **Socratic Challenges:**",
        ])
        for sc in coach.socratic_challenges:
            lines.append(f"  - ❓ *{sc}*")

        if coach.guardrail_warnings:
            for gw in coach.guardrail_warnings:
                lines.append(f"  - {gw}")

        lines.extend([
            f"\n## 4. ⚙️ Operations Manager (Execution & Feasibility)",
            f"- **Feasibility Score:** `{ops.feasibility_score * 100:.0f}%` (Est: `{ops.estimated_weekly_hours_required:.1f}h/week`)",
            f"- **Scheduling Directive:** *{ops.operations_verdict}*",
            f"- **Focus Allocation:**",
        ])
        for fb in ops.scheduled_focus_blocks:
            lines.append(f"  - ⏱️ {fb}")

        lines.extend([
            f"\n---",
            f"## 🚀 Actionable Executive Directives",
        ])
        for idx, d in enumerate(deliberation.actionable_directives, 1):
            lines.append(f"{idx}. {d}")

        return "\n".join(lines)


council_formatter = ExecutiveCouncilFormatter()
