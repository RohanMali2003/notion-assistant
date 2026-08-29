"""Unit tests for Ephemeral Working Memory Store."""

import time
from app.engine.working_memory import WorkingMemoryStore, WorkingMemorySession


def test_working_memory_turn_and_expiry():
    store = WorkingMemoryStore(session_ttl=2.0)
    sender = "test_user_123"

    # Add turn
    store.add_turn(sender, "user", "Hello Ocean")
    store.add_turn(sender, "assistant", "Hello! How can I help?")

    session = store.get_session(sender)
    assert len(session.recent_turns) == 2
    assert session.recent_turns[0]["role"] == "user"

    # Active entity and draft
    store.set_active_entity(sender, "Prof. Smith", "person", {"role": "Advisor"})
    store.set_active_draft(sender, "Prof. Smith", "Follow-up", "Hi Professor...")
    store.add_assumption(sender, "Budget under $500")

    prompt = store.format_working_context_prompt(sender)
    assert "Prof. Smith" in prompt
    assert "Follow-up" in prompt
    assert "Budget under $500" in prompt

    # Test expiry
    session.last_activity_time = time.time() - 10.0
    expired_session = store.get_session(sender)
    assert len(expired_session.recent_turns) == 0
    assert expired_session.active_entity is None
