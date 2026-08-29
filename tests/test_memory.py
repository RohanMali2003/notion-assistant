"""Unit tests for ConversationMemory."""

import pytest
from app.memory import ConversationMemory


def test_conversation_memory_sliding_window():
    mem = ConversationMemory(max_history=4, ttl_seconds=300)
    sender = "test_sliding_window_user_unique"
    mem.clear(sender)

    mem.add_user_message(sender, "Message 1")
    mem.add_assistant_message(sender, "Reply 1")
    mem.add_user_message(sender, "Message 2")
    mem.add_assistant_message(sender, "Reply 2")
    mem.add_user_message(sender, "Message 3")

    history = mem.get_history(sender, max_turns=10)
    # Should only retain max_history=4 items
    assert len(history) == 4
    assert history[0]["content"] == "Reply 1"
    assert history[1]["content"] == "Message 2"
    assert history[2]["content"] == "Reply 2"
    assert history[3]["content"] == "Message 3"


def test_conversation_memory_format_context_prompt():
    mem = ConversationMemory(max_history=6)
    sender = "user_test"

    mem.add_user_message(sender, "list out my high priority tasks")
    mem.add_assistant_message(sender, "📋 Pending Tasks (High Priority): ...")

    context = mem.format_context_prompt(sender)
    assert "User: list out my high priority tasks" in context
    assert "Assistant: 📋 Pending Tasks (High Priority):" in context


def test_conversation_memory_query_state():
    mem = ConversationMemory()
    sender = "user_query"

    mem.update_query_state(sender, last_module="TASKS", last_intent="QUERY_PENDING", priority_filter="High", last_offset=5)
    state = mem.get_last_query_state(sender)

    assert state.get("priority_filter") == "High"
    assert state.get("last_offset") == 5

    mem.clear(sender)
    assert mem.get_last_query_state(sender) == {}
