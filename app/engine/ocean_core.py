"""Ocean Core Orchestrator.

The centralized cognitive intelligence executing the explicit 5-step loop:
1. Build Context (Working Memory + Executive State + Attention + Confidence + Graph)
2. Reason & Reality Diff (Cognitive Stance + Tool Selection)
3. Execute Tools (Strict Input -> Validation -> Mutation -> Event -> Result)
4. Update State (Ephemeral Working Memory & Durable Executive State)
5. Respond (High-clarity Card or Text synthesis)
"""

import logging
import time
from typing import Any, Dict, List, Optional

from app.ai import generate_text
from app.core.cards import Card, CardAction, CardSection
from app.core.logging import get_logger
from app.engine.attention_manager import attention_manager
from app.engine.confidence_manager import confidence_manager
from app.engine.executive_state import executive_state_store
from app.engine.reasoning_engine import (
    ReasoningMode,
    ReasoningPlan,
    RealityDiffType,
    reasoning_engine,
)
from app.engine.working_memory import working_memory
from app.graph_memory_service import graph_memory
from app.tools.registry import capability_registry

logger = get_logger("ocean.core")


class OceanCore:
    """The central conversational operating system."""

    def process_message(
        self,
        text: str,
        sender_id: str,
        notion_client: Optional[Any] = None,
        background_tasks: Optional[Any] = None,
    ) -> str:
        """Process incoming user turn through the explicit 5-step pipeline."""
        start_time = time.time()
        logger.info("Ocean Core processing turn for sender=%s", sender_id)

        # -------------------------------------------------------------
        # STEP 1: BUILD CONTEXT
        # -------------------------------------------------------------
        wm_context = working_memory.format_working_context_prompt(sender_id)
        exec_summary = executive_state_store.format_executive_summary(sender_id)
        graph_ctx = graph_memory.format_graph_context_for_prompt(text) or "None"

        combined_context = f"""=== EXECUTIVE STATE (DURABLE) ===
{exec_summary}

=== WORKING MEMORY (EPHEMERAL) ===
{wm_context}

=== KNOWLEDGE & GRAPH CONTEXT ===
{graph_ctx}
"""

        # -------------------------------------------------------------
        # STEP 2: REASON & REALITY DIFF
        # -------------------------------------------------------------
        plan: ReasoningPlan = reasoning_engine.evaluate_turn(
            user_text=text,
            context_prompt=combined_context,
        )
        logger.info(
            "Reasoning result: mode=%s, reality_diff=%s, tool_calls=%d",
            plan.reasoning_mode.value,
            plan.reality_diff.value,
            len(plan.tool_calls),
        )

        # -------------------------------------------------------------
        # STEP 3: EXECUTE TOOLS
        # -------------------------------------------------------------
        tool_results: List[Dict[str, Any]] = []
        for call in plan.tool_calls:
            logger.info("Invoking capability: %s with args: %s", call.tool_name, call.arguments)
            exec_res = capability_registry.execute(call.tool_name, **call.arguments)
            tool_results.append({
                "tool_name": call.tool_name,
                "success": exec_res.success,
                "data": exec_res.data if exec_res.success else None,
                "error": exec_res.error if not exec_res.success else None,
                "reason": call.reason,
            })

        # -------------------------------------------------------------
        # STEP 4: UPDATE STATE
        # -------------------------------------------------------------
        # 4a. Update working memory
        working_memory.add_turn(sender_id, role="user", content=text)
        
        # 4b. Update durable executive state if reality changed
        if plan.reality_diff == RealityDiffType.HYPOTHESIS_CHANGE and plan.reality_diff_summary:
            executive_state_store.update_fields(sender_id, current_bet=plan.reality_diff_summary)
        elif plan.reality_diff == RealityDiffType.RELATIONSHIP_CHANGE and plan.reality_diff_summary:
            # Index entity into graph memory
            if background_tasks:
                background_tasks.add_task(
                    graph_memory.extract_and_index_entities_from_text, text, "RELATIONSHIP"
                )
            else:
                graph_memory.extract_and_index_entities_from_text(text, "RELATIONSHIP")

        # -------------------------------------------------------------
        # STEP 5: RESPOND & SYNTHESIZE
        # -------------------------------------------------------------
        response_text = self._synthesize_response(
            user_text=text,
            plan=plan,
            tool_results=tool_results,
            sender_id=sender_id,
        )

        working_memory.add_turn(sender_id, role="assistant", content=response_text)
        elapsed_ms = int((time.time() - start_time) * 1000)
        logger.info("Ocean Core finished turn in %dms", elapsed_ms)
        return response_text

    def _synthesize_response(
        self,
        user_text: str,
        plan: ReasoningPlan,
        tool_results: List[Dict[str, Any]],
        sender_id: str,
    ) -> str:
        """Synthesize response using the selected cognitive stance."""
        # If single tool returned rich card content (e.g. today tasks, runway, balance sheet)
        if tool_results:
            first_tool = tool_results[0]
            t_name = first_tool.get("tool_name")
            t_data = first_tool.get("data")

            if t_name == "get_today_tasks" and isinstance(t_data, list):
                mission_rec = executive_state_store.get_state(sender_id).mission
                sections = []
                if mission_rec:
                    sections.append(CardSection(title="Daily Mission", content=f"🎯 *{mission_rec}*", badge="🔥"))
                
                if t_data:
                    task_lines = [f"• {t.get('title')} `[{t.get('priority', 'Med')}]`" for t in t_data]
                    sections.append(CardSection(title="Active Priorities", content="\n".join(task_lines)))
                else:
                    sections.append(CardSection(title="Active Priorities", content="No remaining tasks due today! 🎉"))

                card = Card(
                    header="Today's Attention",
                    sections=sections,
                    actions=[CardAction(id="runway", label="Runway", is_primary=True)],
                    footer="Ocean Core Radar",
                )
                return card.render_text()

            if t_name == "calculate_runway" and isinstance(t_data, dict):
                card = Card(
                    header="Cash Runway Radar",
                    sections=[
                        CardSection(
                            title=None,
                            content=t_data.get("status_summary", "Cash runway up to date."),
                            badge="💳",
                        )
                    ],
                    actions=[CardAction(id="today", label="View Today", is_primary=True)],
                    footer="Finances 2.0 Double-Entry Ledger",
                )
                return card.render_text()

            if t_name == "get_balance_sheet" and isinstance(t_data, dict):
                card = Card(
                    header="Compounding Balance Sheet",
                    sections=[CardSection(title=None, content=t_data.get("formatted_text", "Balance sheet up to date."))],
                    actions=[CardAction(id="runway", label="Runway", is_primary=True)],
                    footer="Ocean Capital Assets",
                )
                return card.render_text()

            if t_name == "create_task" and isinstance(t_data, dict):
                title = t_data.get("title", "Task")
                prio = t_data.get("priority", "Medium")
                return f"✅ Created task: **{title}** (`{prio}`)"

            if t_name == "complete_task" and isinstance(t_data, dict):
                title = t_data.get("title", "Task")
                return f"🎯 Completed task: **{title}**"

        # General LLM Synthesis with Cognitive Stance
        system_prompt = f"""You are Ocean Core, an Executive Cognitive Operating System.
Your current cognitive stance is {plan.reasoning_mode.value}.
- OPERATOR: Be extremely concise, direct, and action-focused.
- ANALYST: Focus on exact numbers, data, ledger facts, and constraints.
- EXECUTIVE: Focus on strategic leverage, 80/20 trade-offs, and opportunity costs.
- COACH: Encourage momentum, address resistance, ask sharp socratic questions.
- DEVILS_ADVOCATE: Challenge hidden assumptions and stress-test risks.

Synthesize a helpful, executive response answering the user directly.
"""
        tool_context = f"Observed Tool Execution Results:\n{tool_results}" if tool_results else "No tool calls executed."
        prompt = f"""User Message: {user_text}

{tool_context}

Provide your response:"""

        try:
            return generate_text(prompt=prompt, system_instruction=system_prompt)
        except Exception as exc:
            logger.error("Error synthesizing response: %s", exc)
            return plan.direct_response_outline or "I have processed your request."


ocean_core = OceanCore()
