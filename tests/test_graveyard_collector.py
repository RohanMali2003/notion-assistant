"""Tests for Automated Graveyard Ingestion and Conversational Autopsy."""

import pytest
import os
import yaml
from pathlib import Path
from unittest.mock import MagicMock

from app.core.graveyard_collector import detect_friction_or_failure, auto_record_graveyard_incident
from app.core.replay import ConversationTurnReplay, ToolCallRecord, replay_store
from cron.autopsy_chats import run_chat_autopsy


def test_detect_friction_user_correction():
    reason = detect_friction_or_failure(
        user_text="no that's wrong, i asked for high priority",
        status="success",
        tool_calls=[],
        final_response="Updated task.",
    )
    assert reason is not None
    assert "User Correction" in reason


def test_detect_friction_execution_error():
    reason = detect_friction_or_failure(
        user_text="What are my tasks?",
        status="error",
        tool_calls=[],
        final_response="Encountered issue.",
    )
    assert reason is not None
    assert "Execution Error" in reason


def test_detect_friction_tool_retry():
    tc = ToolCallRecord(
        tool_name="update_task",
        arguments={"task_id": "123"},
        output="Task updated",
        retry_count=1,
    )
    reason = detect_friction_or_failure(
        user_text="update task",
        status="retried",
        tool_calls=[tc],
        final_response="Done.",
    )
    assert reason is not None
    assert "Tool Friction" in reason


def test_auto_record_graveyard_incident(tmp_path):
    replay = ConversationTurnReplay(
        turn_id="turn_test_autopsy_1",
        timestamp="2026-08-29T17:35:00Z",
        sender_id="test_user_gy",
        user_message="no, that wasn't what i asked",
        prompt_context="History...",
        tool_calls=[],
        developer_traces=["Trace 1"],
        final_response="Sorry about that.",
        duration_ms=120.5,
        status="success",
    )

    path = auto_record_graveyard_incident(replay=replay)
    assert path is not None
    assert os.path.exists(path)

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        assert data["turn_id"] == "turn_test_autopsy_1"
        assert "User Correction" in data["failure_reason"]

    # Cleanup test file
    if os.path.exists(path):
        os.remove(path)


def test_run_chat_autopsy():
    # Insert a replay with error
    replay = ConversationTurnReplay(
        turn_id="turn_autopsy_scan_1",
        timestamp="2026-08-29T17:36:00Z",
        sender_id="test_user_scan",
        user_message="broken turn",
        prompt_context="",
        tool_calls=[],
        developer_traces=[],
        final_response="failed",
        duration_ms=50.0,
        status="error",
    )
    replay_store.record_turn(replay)

    count = run_chat_autopsy(limit=5)
    assert count >= 1
