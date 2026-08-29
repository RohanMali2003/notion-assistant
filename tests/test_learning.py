"""Tests for Course & Subject Study Plan Generator."""

import pytest
from unittest.mock import MagicMock, patch

from app.learning_service import generate_study_plan


@patch("app.learning_service.generate_text")
def test_generate_study_plan(mock_generate):
    mock_generate.return_value = "Week 1: Raft Consensus\nWeek 2: Paxos\nWeek 3: 2PC\nWeek 4: Spanner"

    mock_notion = MagicMock()
    mock_notion.client = MagicMock()

    plan = generate_study_plan(
        topic="Distributed Consensus",
        duration_weeks=4,
        notion_client=mock_notion,
    )

    assert "Study Plan: Distributed Consensus" in plan
    assert "Week 1: Raft Consensus" in plan
