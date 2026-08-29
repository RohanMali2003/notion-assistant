"""Unit tests for Executive State Store."""

import os
import tempfile
from app.engine.executive_state import ExecutiveStateStore, ExecutiveState


def test_executive_state_lifecycle():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_exec_state.db")
        store = ExecutiveStateStore(db_path=db_path)
        sender = "exec_user_1"

        # Default state
        state = store.get_state(sender)
        assert state.sender_id == sender
        assert state.momentum == "stable"
        assert state.mission is None

        # Update fields
        store.update_fields(
            sender,
            mission="Complete Ocean Architecture",
            current_phase="Build Phase 1",
            lead_domino="Ship atomic capability tools",
            current_bet="Conversation-first beats modular routing",
            confidence=0.95,
        )

        updated_state = store.get_state(sender)
        assert updated_state.mission == "Complete Ocean Architecture"
        assert updated_state.lead_domino == "Ship atomic capability tools"
        assert updated_state.current_bet == "Conversation-first beats modular routing"
        assert updated_state.confidence == 0.95

        summary = store.format_executive_summary(sender)
        assert "Active Mission: Complete Ocean Architecture" in summary
        assert "Lead Domino: Ship atomic capability tools" in summary
