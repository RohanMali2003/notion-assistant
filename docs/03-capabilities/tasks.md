# Capability: Tasks & Workspace Operations

The Tasks & Workspace Operations subsystem manages hierarchical task lifecycles, Notion database interactions, batch updates, workspace crawling, and instant rollbacks.

---

## 1. Purpose

Traditional task managers force users to maintain manual checklists, categorize endlessly through UI dropdowns, and struggle with rigid organizational silos.

Ocean treats tasks not as a passive to-do list, but as **executable commitments grounded in real-world priority**. It provides instant conversational capture, batch lifecycle modifications, deep Notion document querying, and transaction-level rollbacks.

---

## 2. Philosophy

- **Optimizes For**:
  - Sub-second conversational capture and 0ms fast-paths (`"today"`).
  - 3-tier entity resolution (RapidFuzz $\rightarrow$ MiniLM embeddings $\rightarrow$ interactive disambiguation).
  - Batch operations across tags, priorities, and date ranges.
  - Fail-safe execution with single-word rollbacks (`"undo"`, `"revert"`).
- **Intentionally Does NOT Optimize For**:
  - Drag-and-drop Kanban micro-management.
  - Infinitely nested task dependencies (handled at the strategic milestone level).
  - Unbounded task accumulation without priority filtering.

---

## 3. Responsibilities

### In-Scope
- Creating, querying, updating, completing, and deleting tasks in the Notion Tasks Tracker DB.
- Resolving natural language date references (*"next Tuesday"*, *"end of month"*, *"in 3 days"*).
- Batch adjustments (*"Postpone all UMass tasks by 3 days"*, *"Mark all LeetCode tasks done"*).
- Crawling the Notion workspace tree to list folder contents and read child blocks (Deep Block QA).
- Maintaining the mutation audit log for instant rollbacks.

### Out-of-Scope
- Setting strategic priorities (governed by the [Strategic Agenda](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/strategic_agenda.md)).
- Direct financial ledger modifications (handled by [Finances 2.0](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/finances.md)).

---

## 4. Mental Model

Think of this subsystem as an **Intelligent Operations Dispatcher**. You tell it what you need done, and it resolves ambiguous task names, applies canonical tag metadata, writes to Notion, and gives you a one-click link and an instant rollback guarantee.

---

## 5. User Experience

- **Capture**: `"Add high priority task: Submit CICS scholarship app due Friday #Schoolwork"`
- **Query**: `"today"` (0ms) or `"What are my high priority tasks?"`
- **Batch Action**: `"Postpone all UMass tasks by 2 days"`
- **Rollback**: `"undo"`
- **What to Expect**: Immediate execution confirmation with clean Markdown formatting and Notion page URLs.
- **What to Never Think About**: Notion block schemas, database IDs, or formula property structures.

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Router as Ingress & Fast-Path Router
    participant Parser as Stage 1 & 2 Parsers
    participant Matcher as 3-Tier Matcher
    participant TaskSvc as Task Action Service
    participant Notion as Notion API Client
    participant Rollback as Rollback Service

    User->>Router: "Mark Distributed Systems Lab 2 done"
    Router->>Parser: Parse TaskActionAnalysis (Action: MARK_DONE)
    Parser->>Matcher: Resolve 'Distributed Systems Lab 2' against Active Tasks
    Matcher-->>TaskSvc: Exact Match: Page ID 'page_9f8a2'
    TaskSvc->>Notion: Update Status -> 'Done'
    TaskSvc->>Rollback: Record MutationRecord (Can revert to 'In progress')
    TaskSvc-->>User: "✅ Marked 'CS 677: Distributed Systems Lab 2' as Done."
```

---

## 7. Subsystem Relationships

- **Executive Runtime**: Completed tasks fire `TASK_COMPLETED` events onto the `EventBus`, updating the World Model and Capital Vector.
- **Notion Schema Engine**: Provides cached property IDs for resilient database writes.
- **Rollback Service**: Maintains the in-memory mutation stack for transactional undo.
- **Fast-Path Engine**: Intercepts `"today"` to query Notion directly with $<5\text{ms}$ latency.

---

## 8. Data Model

### Task Item (Notion Tasks Tracker DB)
| Field | Type | Purpose | Retention |
| :--- | :--- | :--- | :--- |
| `Task Name` | Title | Primary task identifier | Permanent |
| `Status` | Status | `Not started`, `In progress`, `Done`, `Archived` | Permanent |
| `Priority` | Select | `High`, `Medium`, `Low` | Permanent |
| `Tags` | Multi-Select | Canonical category (`Finances`, `Schoolwork`, `Research`, etc.) | Permanent |
| `Due Date` | Date | Target completion date (ISO 8601) | Permanent |

---

## 9. Examples

### Good Example (Batch Action)
```
User: "Postpone all UMass Admin tasks by 3 days"
Ocean: "📅 Updated 4 tasks in #UMass Admin:
• Submit I-20 Extension -> Due Sept 4
• Pay Campus Health Fee -> Due Sept 5
• Upload Immunization Record -> Due Sept 6
• Advisor Check-in Form -> Due Sept 8
(Type 'undo' to revert all)"
```

### Edge Case (Disambiguation Required)
```
User: "Delete lab task"
Ocean: "Found 2 matching tasks for 'lab':
1. CS 677 Lab 2 Benchmark #Schoolwork [Due Sat]
2. Clean lab workspace #Admin [Due Today]

Reply with '1' or '2' to delete."
```

---

## 10. Tradeoffs

- **Direct Notion Writes vs. Offline Local Queue**: Ocean writes directly to Notion via its resilient HTTP client. While this requires network connectivity, it guarantees that Notion remains up to date in real time.
- **Strict Canonical Tags vs. Free-Form Tagging**: Ocean enforces a predefined tag dictionary (`tag_directory.py`) to prevent tag fragmentation and ensure clean analytics.

---

## 11. Future Evolution

- **Predictive Due-Date Estimation**: Automatically suggesting due dates based on historical task completion velocity.
- **Autonomous Subtask Decomposition**: Automatically generating 3-step execution checklists for complex task titles.
