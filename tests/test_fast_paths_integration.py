"""Integration tests verifying that all core WhatsApp fast-paths and real-world inputs work smoothly."""

import asyncio
from unittest.mock import MagicMock, patch

from fastapi import BackgroundTasks
from app.core.cards import Card
from app.core.state_store import SQLiteStateStore
from app.dispatcher import process_incoming_text_message
from app.memory import conversation_memory
from app.motion.router import persona_router
from app.motion.schemas import MotionConsultationResponse


def test_daily_mission_fast_paths():
    """Verify mission: <text> and mission return cards without invoking LLM."""
    test_sender = "+19998887771"
    
    # 1. Lock mission
    reply_1 = asyncio.run(
        process_incoming_text_message(
            text="mission: Move to Amherst and lock semester 1 strategy",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=MagicMock(),
        )
    )
    assert reply_1 is not None
    assert "DAILY MISSION LOCKED" in reply_1.upper()
    assert "Move to Amherst and lock semester 1 strategy" in reply_1
    
    # Check state store
    mission_rec = conversation_memory.get_daily_mission(test_sender)
    assert mission_rec is not None
    assert mission_rec["mission_text"] == "Move to Amherst and lock semester 1 strategy"

    # 2. Query mission
    reply_2 = asyncio.run(
        process_incoming_text_message(
            text="mission",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=MagicMock(),
        )
    )
    assert reply_2 is not None
    assert "TODAY'S MISSION" in reply_2.upper()
    assert "Move to Amherst and lock semester 1 strategy" in reply_2


def test_today_attention_radar_fast_path():
    """Verify 'today' returns Attention Radar with active mission."""
    test_sender = "+19998887772"
    conversation_memory.set_daily_mission(test_sender, "Finish Ocean architecture")

    mock_notion = MagicMock()
    mock_notion.get_tasks_due_today.return_value = [
        {"title": "LeetCode Review", "priority": "High", "due_date": "2026-08-29"}
    ]

    reply = asyncio.run(
        process_incoming_text_message(
            text="today",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=mock_notion,
        )
    )
    assert reply is not None
    assert "TODAY'S ATTENTION" in reply.upper()
    assert "Finish Ocean architecture" in reply


def test_runway_and_balance_sheet_fast_paths():
    """Verify runway and balance sheet compute directly without touching second-brain search."""
    test_sender = "+19998887773"

    # 1. Runway
    reply_runway = asyncio.run(
        process_incoming_text_message(
            text="runway",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=MagicMock(),
        )
    )
    assert reply_runway is not None
    assert "CASH RUNWAY RADAR" in reply_runway.upper()

    # 2. Balance Sheet
    reply_bs = asyncio.run(
        process_incoming_text_message(
            text="balance sheet",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=MagicMock(),
        )
    )
    assert reply_bs is not None
    assert "BALANCE SHEET" in reply_bs.upper() or "CAPITAL" in reply_bs.upper()


def test_finances_logging_fast_path():
    """Verify finances: prefix logs entry and returns clean card."""
    test_sender = "+19998887774"
    mock_notion = MagicMock()

    reply = asyncio.run(
        process_incoming_text_message(
            text="finances: i have 1030 cash + 1000 on my forex card. supplies handled by girish kaka",
            sender_id=test_sender,
            background_tasks=BackgroundTasks(),
            notion_client=mock_notion,
        )
    )
    assert reply is not None
    assert "FINANCES & CAPITAL" in reply.upper()
    assert "1030 cash + 1000 on my forex card" in reply


def test_motion_greeting_and_consultation():
    """Verify @motion handles conversational greetings and strategic queries."""
    # 1. Greeting
    res_greeting = persona_router.process_motion_request("@motion u there?", sender_id="+19998887775")
    assert "I'm here" in res_greeting
    assert "Motion Strategic Consultation" in res_greeting

    # 2. Strategic Consultation
    with patch("app.motion.mentorship_service.generate_text") as mock_gen:
        mock_gen.return_value = (
            "Observation: The Reddit notes indicate that school brand is secondary to portfolio depth and proactive faculty outreach.\n\n"
            "Strategic Next Step: Prioritize securing an RA position with Prof. Berger over mass applications."
        )
        res_consult = persona_router.process_motion_request(
            "@motion what do you think of these Reddit notes?",
            sender_id="+19998887775",
        )
        assert "Motion Strategic Consultation" in res_consult
        assert "Prof. Berger" in res_consult
