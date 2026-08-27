"""Structured JSON Logging and Observability Core for Ocean.

Provides contextual request tracing (request_id, correlation_id, causation_id, sender, channel),
high-precision timing, token/cost tracking, and structured JSON log formatting.
"""

import contextvars
import json
import logging
import sys
import time
import uuid
from typing import Any, Dict, Optional

# Context variables for distributed request tracing
_request_id_ctx = contextvars.ContextVar[str]("request_id", default="")
_correlation_id_ctx = contextvars.ContextVar[str]("correlation_id", default="")
_causation_id_ctx = contextvars.ContextVar[str]("causation_id", default="")
_sender_id_ctx = contextvars.ContextVar[str]("sender_id", default="")
_channel_ctx = contextvars.ContextVar[str]("channel", default="")


def generate_trace_id(prefix: str = "req") -> str:
    """Generate a high-entropy unique trace ID."""
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def set_request_context(
    request_id: Optional[str] = None,
    correlation_id: Optional[str] = None,
    causation_id: Optional[str] = None,
    sender_id: Optional[str] = None,
    channel: Optional[str] = None,
) -> Dict[str, str]:
    """Bind tracing attributes to current async execution context."""
    req_id = request_id or generate_trace_id("req")
    corr_id = correlation_id or req_id
    caus_id = causation_id or req_id

    _request_id_ctx.set(req_id)
    _correlation_id_ctx.set(corr_id)
    _causation_id_ctx.set(caus_id)

    if sender_id is not None:
        _sender_id_ctx.set(sender_id)
    if channel is not None:
        _channel_ctx.set(channel)

    return {
        "request_id": req_id,
        "correlation_id": corr_id,
        "causation_id": caus_id,
        "sender_id": _sender_id_ctx.get(),
        "channel": _channel_ctx.get(),
    }


def get_request_context() -> Dict[str, str]:
    """Retrieve current request context."""
    return {
        "request_id": _request_id_ctx.get(),
        "correlation_id": _correlation_id_ctx.get(),
        "causation_id": _causation_id_ctx.get(),
        "sender_id": _sender_id_ctx.get(),
        "channel": _channel_ctx.get(),
    }


def clear_request_context() -> None:
    """Reset request context variables."""
    _request_id_ctx.set("")
    _correlation_id_ctx.set("")
    _causation_id_ctx.set("")
    _sender_id_ctx.set("")
    _channel_ctx.set("")


class StructuredJSONFormatter(logging.Formatter):
    """Custom logging formatter that outputs JSON objects with request context."""

    def format(self, record: logging.LogRecord) -> str:
        ctx = get_request_context()
        log_entry: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if ctx["request_id"]:
            log_entry["request_id"] = ctx["request_id"]
        if ctx["correlation_id"]:
            log_entry["correlation_id"] = ctx["correlation_id"]
        if ctx["sender_id"]:
            log_entry["sender_id"] = ctx["sender_id"]
        if ctx["channel"]:
            log_entry["channel"] = ctx["channel"]

        # If custom attributes passed in extra
        if hasattr(record, "structured_data") and isinstance(record.structured_data, dict):
            log_entry.update(record.structured_data)

        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, default=str)


def get_logger(name: str = "ocean") -> logging.Logger:
    """Get a standard logger configured for Ocean structured logging."""
    return logging.getLogger(name)


def log_request_summary(
    logger: logging.Logger,
    *,
    handler: str,
    latency_ms: float,
    intent: Optional[str] = None,
    success: bool = True,
    llm_calls: int = 0,
    tokens: int = 0,
    cost: float = 0.0,
    exception: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> None:
    """Log an end-to-end structured operational summary for an ingress request."""
    ctx = get_request_context()
    summary: Dict[str, Any] = {
        "event_type": "request_summary",
        "request_id": ctx["request_id"] or generate_trace_id("req"),
        "correlation_id": ctx["correlation_id"] or ctx["request_id"],
        "sender_id": ctx["sender_id"],
        "channel": ctx["channel"],
        "intent": intent or "UNKNOWN",
        "handler": handler,
        "latency_ms": round(latency_ms, 2),
        "llm_calls": llm_calls,
        "tokens": tokens,
        "cost": cost,
        "success": success,
        "exception": exception,
    }
    if extra:
        summary.update(extra)

    record = logging.LogRecord(
        name=logger.name,
        level=logging.INFO if success else logging.ERROR,
        pathname="",
        lineno=0,
        msg=f"[{summary['channel'] or 'api'}] {summary['intent']} -> {handler} ({summary['latency_ms']}ms, success={success})",
        args=(),
        exc_info=None,
    )
    record.structured_data = summary
    logger.handle(record)
