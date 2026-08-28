# Event Flow

Ocean uses an asynchronous, decoupled event bus to ensure that tactical executions (task completion, bill payments, code pushes) automatically feed strategic intelligence without adding latency to chat responses.

---

## 1. Purpose & Decoupling Invariant

When an operator marks a task done or posts an expense over WhatsApp, the webhook response must complete within milliseconds. However, multiple background subsystems need to react to that event:
- Updating the 7-Dimensional Capital Vector.
- Recording an atomic `EvidenceItem` for weekly trajectory analysis.
- Recalculating cash runway and budget envelope burn.
- Checking if a critical-path milestone dependency has been satisfied.

Ocean decouples these concerns using an in-process **Asynchronous Event Bus** (`app/core/event_bus.py`).

```mermaid
graph TD
    UserAction["Operator Action (e.g. 'Mark Task Done')"] --> Handler["Module Execution Handler"]
    Handler --> DB["Primary State Mutation (Notion / SQLite)"]
    Handler --> Publish["EventBus.publish(Event)"]
    Handler -->> Reply["Fast User Reply (<1s)"]

    Publish --> Bus["In-Process Event Bus (Async)"]
    
    subgraph Subscribers["Background Subscribers"]
        Sub1["Evidence Pipeline (data/motion/evidence/)"]
        Sub2["Capital Ledger (ΔC Vector Calculation)"]
        Sub3["Strategic Drift Detector (Alignment Index)"]
        Sub4["Milestone DAG (Critical Path Tracker)"]
    end

    Bus --> Sub1
    Bus --> Sub2
    Bus --> Sub3
    Bus --> Sub4
```

---

## 2. Canonical Event Taxonomy

All events inherit from a typed base event structure with timestamping and payload schemas:

| Event Type | Trigger Source | Payload Contents | Primary Subscribers |
| :--- | :--- | :--- | :--- |
| `TASK_COMPLETED` | `task_action_service.py` | Task ID, Title, Tag, Priority, Completion Time | Evidence Pipeline, Capital Ledger, Milestone DAG |
| `EXPENSE_LOGGED` | `ledger.py` / `finance_service.py` | Txn ID, Amount USD, Category, Account, Merchant | Capital Ledger, Runway Forecaster, Budget Service |
| `LEETCODE_PRACTICED`| `leetcode_service.py` | Problem Title, Difficulty, Category, Complexity | Learning Service, Capital Ledger (Technical) |
| `CRM_TOUCHPOINT` | `runtime.py` | Contact ID, Person/Org, Next Move, Upside | Opportunity CRM, Trajectory Synthesis |
| `DECISION_RECORDED` | `runtime.py` | Decision ID, Title, Prediction, Review Date | Decision Journal, Cron Calibration Checker |
| `CONSTITUTION_AMENDED` | `constitution.py` | New Version, Ratification Timestamp, Audit Entry | Strategic Model, Executive Staff Memory |

---

## 3. Asynchronous Publish-Subscribe Implementation

```python
class EventBus:
    """Thread-safe, asynchronous in-process event bus."""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Event], Awaitable[None]]]] = defaultdict(list)
        self._lock = asyncio.Lock()

    def subscribe(self, event_type: str, handler: Callable[[Event], Awaitable[None]]) -> None:
        """Register an async subscriber for a specific event type."""
        self._subscribers[event_type].append(handler)

    async def publish(self, event: Event) -> None:
        """Broadcast event to all registered subscribers with isolated error handling."""
        handlers = self._subscribers.get(event.type, [])
        for handler in handlers:
            try:
                # Execute in background task to avoid blocking bus loop
                asyncio.create_task(self._safe_execute(handler, event))
            except Exception as e:
                logger.error(f"EventBus error dispatching {event.type}: {e}", exc_info=True)

    async def _safe_execute(self, handler: Callable[[Event], Awaitable[None]], event: Event) -> None:
        try:
            await handler(event)
        except Exception as e:
            logger.error(f"Subscriber failure on event {event.type}: {e}", exc_info=True)
```

---

## 4. Error Isolation & Fault Tolerance

- **Isolated Subscriber Failure**: If a subscriber (e.g., the Evidence Pipeline) encounters an exception, the error is logged to structured logs with full stack traces, but **does not affect other subscribers** and **never causes the webhook to fail**.
- **Idempotent Ingestion**: Subscribers record event IDs to prevent duplicate processing if an upstream webhook retries delivery.
- **Graceful Drain on Shutdown**: On application termination, the runtime waits up to $5.0\text{s}$ for in-flight background subscriber tasks to flush to disk.
