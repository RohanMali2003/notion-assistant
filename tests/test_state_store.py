"""Unit tests for SQLiteStateStore and process restart state persistence."""

import os
import tempfile
import time
from app.core.state_store import SQLiteStateStore


def test_sqlite_state_store_sessions_and_messages():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        store = SQLiteStateStore(db_path=db_path, max_history=5)

        store.add_user_message("user_1", "Hello assistant")
        store.add_assistant_message("user_1", "Hello! How can I help?", module="MIND")
        store.add_user_message("user_1", "List my tasks")

        history = store.get_history("user_1", max_turns=10)
        assert len(history) == 3
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Hello assistant"
        assert history[1]["role"] == "assistant"
        assert history[1]["module"] == "MIND"
        assert history[2]["role"] == "user"
        assert history[2]["content"] == "List my tasks"


def test_sqlite_state_store_pending_menu_and_ttl():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        store = SQLiteStateStore(db_path=db_path, default_menu_ttl_seconds=1)

        menu_data = {
            "module": "TASK_ACTION",
            "candidates": [{"title": "Buy milk", "page_id": "p1"}, {"title": "Buy eggs", "page_id": "p2"}],
        }
        store.set_pending_menu("user_1", menu_data, ttl_seconds=1)

        active_menu = store.get_pending_menu("user_1")
        assert active_menu is not None
        assert len(active_menu["candidates"]) == 2

        # Simulate expiration
        time.sleep(1.1)
        expired_menu = store.get_pending_menu("user_1")
        assert expired_menu is None


def test_sqlite_state_store_mutation_rollback_stack():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        store = SQLiteStateStore(db_path=db_path, max_mutations=5)

        mut1 = store.record_mutation("user_1", "CREATE_TASK", target_title="Task 1")
        mut2 = store.record_mutation("user_1", "UPDATE_STATUS", target_title="Task 2")

        last = store.get_last_mutation("user_1")
        assert last is not None
        assert last["target_title"] == "Task 2"

        popped = store.pop_last_mutation("user_1")
        assert popped["target_title"] == "Task 2"

        last_after = store.get_last_mutation("user_1")
        assert last_after["target_title"] == "Task 1"


def test_state_persistence_across_process_restarts():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")

        # Process 1
        store1 = SQLiteStateStore(db_path=db_path)
        store1.add_user_message("user_restart", "Remember this message")
        store1.set_pending_menu("user_restart", {"module": "DISAMBIGUATION", "candidates": [1, 2, 3]}, ttl_seconds=3600)
        store1.record_mutation("user_restart", "CREATE_TASK", target_title="Survives Restart")
        del store1

        # Process 2 (simulating cold start / new container)
        store2 = SQLiteStateStore(db_path=db_path)
        history = store2.get_history("user_restart")
        assert len(history) == 1
        assert history[0]["content"] == "Remember this message"

        menu = store2.get_pending_menu("user_restart")
        assert menu is not None
        assert menu["candidates"] == [1, 2, 3]

        mutation = store2.get_last_mutation("user_restart")
        assert mutation is not None
        assert mutation["target_title"] == "Survives Restart"


def test_sqlite_state_store_idempotency():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        store = SQLiteStateStore(db_path=db_path)

        # First check -> not processed
        assert store.check_idempotency("msg_key_100") is None

        # Record processing
        store.record_idempotency("msg_key_100", response_text="Task created: Buy milk", ttl_seconds=10)

        # Second check -> already processed
        cached = store.check_idempotency("msg_key_100")
        assert cached == "Task created: Buy milk"

