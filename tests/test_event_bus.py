"""Unit tests for EventBus and SQLite Event Log."""

import os
import tempfile
import time
from app.core.event_bus import DomainEvent, EventBus
from app.core.logging import clear_request_context, set_request_context


def test_event_bus_publish_and_logging():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        bus = EventBus(db_path=db_path)

        set_request_context(
            request_id="req_test_100",
            correlation_id="corr_test_200",
            causation_id="caus_test_300",
            sender_id="whatsapp:+1234567890",
        )

        evt = bus.publish(
            "task.completed",
            payload={"task_id": "t1", "title": "Finish report"},
            aggregate_id="t1",
            aggregate_type="task",
        )

        assert evt.event_type == "task.completed"
        assert evt.correlation_id == "corr_test_200"
        assert evt.causation_id == "caus_test_300"
        assert evt.sender_id == "whatsapp:+1234567890"

        # Query events from database
        recent = bus.get_recent_events(event_type="task.completed")
        assert len(recent) == 1
        assert recent[0].aggregate_id == "t1"
        assert recent[0].payload["title"] == "Finish report"

        # Query by correlation ID
        corr_events = bus.get_events_for_correlation("corr_test_200")
        assert len(corr_events) == 1
        assert corr_events[0].event_id == evt.event_id

        clear_request_context()


def test_event_bus_subscribers_and_error_isolation():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test_ocean.db")
        bus = EventBus(db_path=db_path)

        received_events = []

        def failing_subscriber(event: DomainEvent):
            raise ValueError("Deliberate subscriber failure")

        def successful_subscriber(event: DomainEvent):
            received_events.append(event)

        bus.subscribe("finance.entry_posted", failing_subscriber)
        bus.subscribe("finance.entry_posted", successful_subscriber)

        # Publishing should NOT raise despite failing_subscriber
        evt = bus.publish(
            "finance.entry_posted",
            payload={"amount": 42.50, "account": "Checking"},
            aggregate_id="entry_999",
            aggregate_type="journal_entry",
        )

        # Successful subscriber still received the event
        assert len(received_events) == 1
        assert received_events[0].payload["amount"] == 42.50

        # Event was still persisted to SQLite log
        logged = bus.get_recent_events("finance.entry_posted")
        assert len(logged) == 1
