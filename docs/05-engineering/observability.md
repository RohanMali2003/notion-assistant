# Engineering: Observability & Logging

Ocean implements structured JSON logging, context correlation tracing, latency instrumentation, and mutation audit logs across all execution pathways.

---

## 1. Structured JSON Logging Architecture

All logging across the codebase uses the structured logger defined in `app/core/logging.py`. Logs are emitted as structured JSON objects to `stdout`, making them immediately indexable by Render log streams, Datadog, or cloud monitoring agents.

```json
{
  "timestamp": "2026-08-28T16:54:10.124Z",
  "level": "INFO",
  "logger": "notion-assistant.dispatcher",
  "trace_id": "tr_8f3a9b2c",
  "module": "FINANCES",
  "action": "POST_TRANSACTION",
  "duration_ms": 142.5,
  "message": "Posted balanced double-entry transaction txn_9d81f2 ($45.00 at Stop & Shop)."
}
```

---

## 2. Context Propagation & Correlation IDs

Every inbound request (WhatsApp webhook, Telegram update, GitHub push) is assigned a unique `trace_id` (e.g. `tr_8f3a9b2c`) at the FastAPI router level.

This `trace_id` is propagated through Python's `contextvars` to:
1. Stage 1 & 2 LLM parsing invocations.
2. Domain module execution handlers.
3. Asynchronous background event bus dispatchers.
4. Outbound messaging clients.

If an error occurs in a background subscriber minutes later, the `trace_id` links the error directly back to the original user message.

---

## 3. Latency Instrumentation & SLAs

Ocean measures and logs execution time for critical path operations:

```mermaid
graph LR
    Ingress["Webhook Ingress"] -->|Timer Start| P["Stage 1 & 2 Parsing"]
    P -->|Log: parse_duration_ms| E["Module Handler"]
    E -->|Log: db_duration_ms| N["Notion / SQLite Sync"]
    N -->|Log: total_duration_ms| Reply["Outbound Response"]
```

### Monitored Latency Benchmarks:
- **Fast-Path Latency**: Target $<5\text{ms}$ (Triggers warning if $>20\text{ms}$).
- **Gemini Structured Parsing**: Target $<1200\text{ms}$ (Triggers warning if $>3000\text{ms}$).
- **Notion API Client Calls**: Target $<400\text{ms}$ (Triggers backoff if $>1500\text{ms}$).

---

## 4. Mutation Audit Trail

Every state-modifying action records an immutable record in `app/rollback_service.py`:
- `mutation_id`: Unique identifier for the operation.
- `action_type`: `CREATE_TASK`, `POST_TRANSACTION`, `APPEND_BLOCKS`, etc.
- `rollback_payload`: Exact JSON payload required to reverse the mutation.
- `timestamp`: UTC timestamp of execution.
