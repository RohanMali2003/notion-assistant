"""Unit tests for Ocean structured logging and request context."""

import json
import logging
from app.core.logging import (
    StructuredJSONFormatter,
    clear_request_context,
    generate_trace_id,
    get_request_context,
    log_request_summary,
    set_request_context,
)


def test_generate_trace_id():
    tid = generate_trace_id("test")
    assert tid.startswith("test_")
    assert len(tid) > 10


def test_request_context_lifecycle():
    clear_request_context()
    ctx_empty = get_request_context()
    assert ctx_empty["request_id"] == ""
    assert ctx_empty["channel"] == ""

    set_request_context(
        request_id="req_123",
        correlation_id="corr_456",
        sender_id="whatsapp:+19998887777",
        channel="whatsapp",
    )
    ctx = get_request_context()
    assert ctx["request_id"] == "req_123"
    assert ctx["correlation_id"] == "corr_456"
    assert ctx["sender_id"] == "whatsapp:+19998887777"
    assert ctx["channel"] == "whatsapp"

    clear_request_context()
    assert get_request_context()["request_id"] == ""


def test_structured_json_formatter():
    formatter = StructuredJSONFormatter()
    set_request_context(request_id="req_abc", channel="whatsapp", sender_id="user_1")
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="Test message",
        args=(),
        exc_info=None,
    )
    output = formatter.format(record)
    data = json.loads(output)

    assert data["level"] == "INFO"
    assert data["message"] == "Test message"
    assert data["request_id"] == "req_abc"
    assert data["channel"] == "whatsapp"
    assert data["sender_id"] == "user_1"
    clear_request_context()


def test_log_request_summary(caplog):
    logger = logging.getLogger("test.summary")
    set_request_context(request_id="req_xyz", sender_id="user_2", channel="telegram")
    with caplog.at_level(logging.INFO):
        log_request_summary(
            logger,
            handler="execute_task_action",
            latency_ms=45.2,
            intent="TASK_ACTION",
            success=True,
            llm_calls=1,
            tokens=250,
            cost=0.0005,
        )
    assert len(caplog.records) > 0
    record = caplog.records[-1]
    assert hasattr(record, "structured_data")
    assert record.structured_data["handler"] == "execute_task_action"
    assert record.structured_data["latency_ms"] == 45.2
    assert record.structured_data["success"] is True
    clear_request_context()
