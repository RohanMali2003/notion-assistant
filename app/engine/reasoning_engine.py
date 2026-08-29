"""Reasoning Engine and Reality Diff for Ocean Core.

Determines cognitive stance (Operator, Analyst, Executive, Coach, Devil's Advocate),
detects whether user input changed reality, and selects atomic capability tools.
"""

from enum import Enum
import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.ai import generate_structured
from app.core.logging import get_logger
from app.tools.registry import capability_registry

logger = get_logger("ocean.engine.reasoning")


class RealityDiffType(str, Enum):
    """Types of reality changes detected from incoming messages."""
    NO_CHANGE = "NO_CHANGE"
    LEDGER_CHANGE = "LEDGER_CHANGE"
    RELATIONSHIP_CHANGE = "RELATIONSHIP_CHANGE"
    HYPOTHESIS_CHANGE = "HYPOTHESIS_CHANGE"
    STATE_CHANGE = "STATE_CHANGE"


class ReasoningMode(str, Enum):
    """Cognitive stances adopted by the conversation engine."""
    OPERATOR = "OPERATOR"              # Fast, execution-oriented, crisp
    ANALYST = "ANALYST"                # Quantitative, double-entry ledger, facts
    EXECUTIVE = "EXECUTIVE"            # Strategic leverage, trade-offs, lead domino
    COACH = "COACH"                    # Accountability, energy, socratic questions
    DEVILS_ADVOCATE = "DEVILS_ADVOCATE"# Blind spots, downside risks, stress-testing


class ToolCallDecision(BaseModel):
    """Structured decision on tool execution."""
    tool_name: str = Field(description="Name of the atomic capability to invoke")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="Arguments to pass to the tool")
    reason: str = Field(description="Why this capability is needed")


class ReasoningPlan(BaseModel):
    """Complete reasoning assessment and capability dispatch plan."""
    reality_diff: RealityDiffType = Field(default=RealityDiffType.NO_CHANGE, description="Whether and how reality changed")
    reality_diff_summary: Optional[str] = Field(default=None, description="Brief explanation of reality change")
    reasoning_mode: ReasoningMode = Field(default=ReasoningMode.OPERATOR, description="Selected cognitive stance")
    tool_calls: List[ToolCallDecision] = Field(default_factory=list, description="Ordered list of tool calls to make")
    direct_response_outline: Optional[str] = Field(default=None, description="Outline for response if no tools needed")


REASONING_SYSTEM_INSTRUCTION = """You are Ocean Core, an Executive Cognitive Operating System.
Your job is to analyze the user's message in light of their working memory, executive state, and attention radar.

You must determine:
1. Reality Diff: Did this message change reality?
   - NO_CHANGE: Questions, greetings, clarifications, general chatter.
   - LEDGER_CHANGE: Money spent, income received, funds moved ("spent $15 on lunch").
   - RELATIONSHIP_CHANGE: People met, conversations, networking ("met Prof. Smith today").
   - HYPOTHESIS_CHANGE: New strategic idea, plan pivot, university choice ("thinking about Stanford").
   - STATE_CHANGE: Task completed, priority changed, habit logged.

2. Reasoning Mode:
   - OPERATOR: Routine execution, task management, quick lookups.
   - ANALYST: Financial runway, budget numbers, ledger metrics.
   - EXECUTIVE: High-level strategy, trade-offs, opportunity costs, prioritization.
   - COACH: Accountability, momentum, focus, habits.
   - DEVILS_ADVOCATE: Identifying risks, blind spots, assumptions.

3. Tool Calls:
   Available capabilities include:
   - Tasks: create_task, get_today_tasks, complete_task, update_task, delete_task, search_tasks
   - Finance: calculate_runway, get_balance_sheet, log_expense, query_ledger
   - Workspace: search_workspace, append_workspace_entry, read_workspace_doc
   - Memory: query_graph, remember_fact
   - Learning: build_study_plan, review_leetcode_solution
   - Communications: draft_communication, schedule_followup
"""


class ReasoningEngine:
    """Orchestrates reasoning, reality diff detection, and tool execution."""

    def evaluate_turn(
        self,
        user_text: str,
        context_prompt: str,
    ) -> ReasoningPlan:
        """Analyze message and produce an actionable ReasoningPlan."""
        prompt = f"""Context:
{context_prompt}

User Message:
{user_text}
"""
        fallback_plan = ReasoningPlan(
            reality_diff=RealityDiffType.NO_CHANGE,
            reasoning_mode=ReasoningMode.OPERATOR,
            tool_calls=[],
        )

        try:
            plan = generate_structured(
                prompt=prompt,
                schema=ReasoningPlan,
                system_instruction=REASONING_SYSTEM_INSTRUCTION,
                fallback_default=fallback_plan,
            )
            return plan
        except Exception as exc:
            logger.warning("Reasoning generation fallback triggered: %s", exc)
            return fallback_plan


reasoning_engine = ReasoningEngine()
