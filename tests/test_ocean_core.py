"""Unit tests for OceanCore 5-step cognitive operating system pipeline."""

from unittest.mock import MagicMock, patch
from app.engine.ocean_core import OceanCore
from app.engine.reasoning_engine import (
    ReasoningMode,
    ReasoningPlan,
    RealityDiffType,
    ToolCallDecision,
)
from app.engine.working_memory import working_memory


def test_ocean_core_5_step_execution_with_tool():
    core = OceanCore()
    sender = "test_user_core_1"

    mock_plan = ReasoningPlan(
        reality_diff=RealityDiffType.STATE_CHANGE,
        reality_diff_summary="Completed task",
        reasoning_mode=ReasoningMode.OPERATOR,
        tool_calls=[
            ToolCallDecision(
                tool_name="complete_task",
                arguments={"task_id_or_title": "Write thesis"},
                reason="User marked task as done",
            )
        ],
    )

    with patch("app.engine.ocean_core.reasoning_engine.evaluate_turn", return_value=mock_plan):
        with patch("app.engine.ocean_core.capability_registry.execute") as mock_exec:
            mock_exec.return_value = MagicMock(
                success=True,
                data={"id": "task_1", "title": "Write thesis", "status": "Done"},
            )

            reply = core.process_message(
                text="done with thesis",
                sender_id=sender,
            )

            assert "Completed task: **Write thesis**" in reply
            
            # Check that turn was recorded in working memory
            session = working_memory.get_session(sender)
            assert len(session.recent_turns) >= 2


def test_ocean_core_today_attention_radar():
    core = OceanCore()
    sender = "test_user_core_2"

    mock_plan = ReasoningPlan(
        reality_diff=RealityDiffType.NO_CHANGE,
        reasoning_mode=ReasoningMode.OPERATOR,
        tool_calls=[
            ToolCallDecision(
                tool_name="get_today_tasks",
                arguments={},
                reason="User inquired about today's tasks",
            )
        ],
    )

    with patch("app.engine.ocean_core.reasoning_engine.evaluate_turn", return_value=mock_plan):
        with patch("app.engine.ocean_core.capability_registry.execute") as mock_exec:
            mock_exec.return_value = MagicMock(
                success=True,
                data=[
                    {"id": "t1", "title": "LeetCode daily", "priority": "High"},
                    {"id": "t2", "title": "Read research paper", "priority": "Med"},
                ],
            )

            reply = core.process_message(
                text="what's on my plate?",
                sender_id=sender,
            )

            assert "TODAY'S ATTENTION" in reply.upper()
            assert "LeetCode daily" in reply
            assert "Read research paper" in reply
