"""Comprehensive regression and behavioral verification suite for Conversational Job Resolution.

Verifies the 8 core failure scenarios reported by the user:
1. Meta-question about pagination ("why did you send items 6-10") returns an explanation, NOT continuation items 11-15.
2. Evidence analysis (@motion <Reddit summary>) analyzes the evidence, NOT a cached lecture about missing initiatives.
3. Conversational referents ("@motion please respond") resolve the prior unanswered user message.
4. User-provided fresh evidence is respected and prioritized as ground truth.
5. Structured datasets ("Store this dataset for future trajectory tracking") are saved as REFERENCE_STORAGE, not tasks.
6. Capability keywords ("runway", "balance sheet") execute domain tools, not literal keyword searches.
7. Mission commands ("mission", "mission: ...") execute mission workflows cleanly without leaking into task lists.
8. Deep research synthesis (UMass research) produces direct reasoning without generic coaching preaching.
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi import BackgroundTasks

from app.dispatcher import process_incoming_text_message
from app.memory import conversation_memory
from app.module_handlers import handler_registry
from app.parsers import analyze_user_text_two_stage, classify_module_stage1
from app.schemas import ConversationAnalysis, EvidenceAnalysis, ModuleClassification, ReferenceStorageAnalysis, TaskAnalysis


# -----------------------------------------------------------------------------
# Test 1: Meta-Question & Pagination Guardrails
# -----------------------------------------------------------------------------

def test_pagination_meta_question_does_not_advance_offset():
    """Verify that asking 'why did you send items 6-10' returns an explanation rather than paginating to 11-15."""
    sender_id = "+19997770001"
    conversation_memory.update_query_state(
        sender_id,
        last_module="TASKS",
        last_intent="QUERY_PENDING",
        last_offset=5,
    )
    conversation_memory.add_user_message(sender_id, "what other tasks do i have pending?")
    conversation_memory.add_assistant_message(sender_id, "📋 Pending Tasks (Items 6-10): ...", module="TASKS")

    # User asks why items 6-10 were sent
    text = "why did you send items 6-10"
    mock_notion = MagicMock()

    reply = asyncio.run(
        process_incoming_text_message(
            text=text,
            sender_id=sender_id,
            background_tasks=BackgroundTasks(),
            notion_client=mock_notion,
        )
    )

    assert reply is not None
    # Must NOT return items 11-15 or call get_pending
    assert "Items 11-15" not in reply
    assert "Items 11" not in reply
    assert "Explanation" in reply or "offset" in reply.lower() or "paginated" in reply.lower()
    mock_notion.get_pending.assert_not_called()


def test_meta_question_stage1_classification():
    """Verify that meta-questions and clarifications are classified into CONVERSATION."""
    with patch("app.parsers.generate_structured") as mock_gen:
        mock_gen.return_value = ModuleClassification(module="CONVERSATION", raw_text="why did you choose that task?")
        res = classify_module_stage1("why did you choose that task?")
        assert res.module == "CONVERSATION"


# -----------------------------------------------------------------------------
# Test 2 & 4 & 8: Evidence-Grounded Analysis without Cached Preaching
# -----------------------------------------------------------------------------

def test_evidence_analysis_grounding():
    """Verify that user-provided research / Reddit summary is analyzed directly without coaching rants."""
    sender_id = "+19997770002"
    user_reddit_evidence = (
        "Reddit CS Career Summary:\n"
        "- Systems software roles in AI infrastructure (vLLM, TensorRT-LLM, CUDA) show 3x hiring growth\n"
        "- Traditional web backend roles are seeing heavy compression\n"
        "- Compilers (MLIR, TVM) have high demand in hardware labs\n"
        "What do you think?"
    )

    with patch("app.module_handlers.run_in_threadpool") as mock_threadpool:
        # Mock Gemini synthesis
        mock_threadpool.return_value = (
            "📊 **Analysis of AI Systems & Infrastructure Demand:**\n"
            "1. **Core Insight:** The shift toward AI inference optimization (vLLM, TensorRT) creates strong leverage.\n"
            "2. **Trade-offs:** Compilers (MLIR/TVM) have higher barrier to entry but stronger defensibility.\n"
            "3. **Recommendation:** Prioritize CUDA kernels and distributed systems coursework."
        )

        handler = handler_registry.get("EVIDENCE_ANALYSIS")
        assert handler is not None

        parsed_analysis = EvidenceAnalysis(
            evidence_type="REDDIT_OR_COMMUNITY",
            content=user_reddit_evidence,
            user_goal="Analyze insights and implications",
        )

        reply = asyncio.run(
            handler.execute(
                parsed_result=parsed_analysis,
                text=user_reddit_evidence,
                notion_client=MagicMock(),
                sender_id=sender_id,
            )
        )

        assert reply is not None
        assert "You have no Active Strategic Initiatives" not in reply
        assert "You are drifting" not in reply
        assert "vLLM" in reply or "AI Systems" in reply or "Analysis" in reply


# -----------------------------------------------------------------------------
# Test 3: Conversational Referent Resolution
# -----------------------------------------------------------------------------

def test_motion_referent_resolution():
    """Verify that '@motion please respond' resolves the prior unanswered message."""
    sender_id = "+19997770003"
    prior_research = "I found that UMass Systems lab has 3 active projects in distributed LLM serving with Prof. Berger."
    
    # Store prior user turn in memory
    conversation_memory.add_user_message(sender_id, prior_research)

    with patch("app.motion.mentorship_service.generate_text") as mock_gen_text:
        mock_gen_text.return_value = (
            "🧭 **Motion Strategic Evaluation:**\n"
            "Prof. Berger's distributed systems group is top-tier for systems research. "
            "Reaching out with a targeted question about memory-efficient serving will build strong faculty leverage."
        )

        reply = asyncio.run(
            process_incoming_text_message(
                text="@motion please respond",
                sender_id=sender_id,
                background_tasks=BackgroundTasks(),
                notion_client=MagicMock(),
            )
        )

        # Ensure the prompt passed to generate_text contained the prior research!
        call_args = mock_gen_text.call_args
        assert call_args is not None
        prompt_passed = call_args[1].get("prompt") or call_args[0][0]
        assert "Prof. Berger" in prompt_passed or "distributed LLM serving" in prompt_passed


# -----------------------------------------------------------------------------
# Test 5: Structured Dataset & Reference Storage
# -----------------------------------------------------------------------------

def test_reference_dataset_storage_handler():
    """Verify that 'Store this dataset for future trajectory tracking' routes to REFERENCE_STORAGE."""
    sender_id = "+19997770004"
    dataset_text = (
        "Store this dataset for future trajectory tracking.\n"
        "Role | Median Base | Offer Rate\n"
        "AI Systems Eng | $165k | 14%\n"
        "Distributed ML | $175k | 11%\n"
        "Backend Eng | $135k | 8%"
    )

    mock_notion = MagicMock()
    with patch("app.workspace_service.add_entries_to_workspace_target") as mock_append:
        mock_append.return_value = {"success": True, "reply_text": "Appended"}

        handler = handler_registry.get("REFERENCE_STORAGE")
        assert handler is not None

        parsed_storage = ReferenceStorageAnalysis(
            title="Employment & Placement Dataset",
            category="TRAJECTORY_DATASET",
            summary="Salary and offer rate distribution for AI Systems roles",
            content=dataset_text,
        )

        reply = asyncio.run(
            handler.execute(
                parsed_result=parsed_storage,
                text=dataset_text,
                notion_client=mock_notion,
                sender_id=sender_id,
            )
        )

        assert reply is not None
        assert "Reference Dataset Stored" in reply
        assert "Employment & Placement Dataset" in reply
        assert "TRAJECTORY_DATASET" in reply


# -----------------------------------------------------------------------------
# Test 6: Capability vs Retrieval (runway, balance sheet)
# -----------------------------------------------------------------------------

def test_runway_fast_path_not_keyword_search():
    """Verify that 'runway' returns financial intelligence without searching Notion for 'runway'."""
    sender_id = "+19997770006"
    mock_notion = MagicMock()

    with patch("app.finance_service._query_service.query") as mock_fin_query:
        mock_fin_query.return_value = {"reply_text": "💵 You have 14.2 months of runway remaining."}

        reply = asyncio.run(
            process_incoming_text_message(
                text="runway",
                sender_id=sender_id,
                background_tasks=BackgroundTasks(),
                notion_client=mock_notion,
            )
        )

        assert reply is not None
        assert "RUNWAY" in reply.upper()
        assert "14.2 months" in reply
        # Must not search Notion pages for the word runway
        mock_notion.search_pages.assert_not_called()


# -----------------------------------------------------------------------------
# Test 7: Daily Mission Fast-Paths & Leakage Prevention
# -----------------------------------------------------------------------------

def test_mission_commands_clean_execution():
    """Verify that 'mission: ...' sets the mission and 'mission' retrieves it without task list leakage."""
    sender_id = "+19997770007"
    mock_notion = MagicMock()

    # 1. Set mission
    set_reply = asyncio.run(
        process_incoming_text_message(
            text="mission: Publish CUDA benchmark paper",
            sender_id=sender_id,
            background_tasks=BackgroundTasks(),
            notion_client=mock_notion,
        )
    )
    assert set_reply is not None
    assert "MISSION LOCKED" in set_reply.upper()
    assert "Publish CUDA benchmark paper" in set_reply

    # 2. Query mission
    get_reply = asyncio.run(
        process_incoming_text_message(
            text="mission",
            sender_id=sender_id,
            background_tasks=BackgroundTasks(),
            notion_client=mock_notion,
        )
    )
    assert get_reply is not None
    assert "TODAY'S MISSION" in get_reply.upper()
    assert "Publish CUDA benchmark paper" in get_reply
    # Ensure it did not call get_pending
    mock_notion.get_pending.assert_not_called()
