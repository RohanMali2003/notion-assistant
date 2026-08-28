# Execution Pipeline

The Ocean execution pipeline converts ambiguous, multi-intent natural language into typed, validated, and reversible state mutations across databases.

---

## 1. Pipeline Overview

Rather than passing all tool definitions into a single, massive LLM prompt (which creates tool-hallucination and parameter confusion), Ocean uses a **deterministic two-stage classification and extraction pipeline**.

```mermaid
graph TD
    Input["Raw User Input"] --> FastPath{"1. Regex Fast-Path Match?"}
    FastPath -->|Matched (today/undo/capital)| FPExec["0ms Fast-Path Execution"]
    FastPath -->|No Match| Persona{"2. Persona Prefix Check?"}
    
    Persona -->|"council ..."| CouncilExec["Executive Council Multi-Mind Deliberation"]
    Persona -->|"motion ..."| MotionExec["Strategic Mentorship Engine"]
    Persona -->|Standard Message| Stage1["3. Stage 1: Module Classifier (Gemini)"]
    
    Stage1 --> Router{"Target Module?"}
    Router -->|FINANCES| S2_Fin["Stage 2: FinanceActionAnalysis Parser"]
    Router -->|TASKS| S2_Task["Stage 2: TaskAnalysis Parser"]
    Router -->|TASK_ACTION| S2_Action["Stage 2: TaskActionAnalysis Parser"]
    Router -->|BATCH_TASK_ACTION| S2_Batch["Stage 2: BatchTaskAction Parser"]
    Router -->|DOCUMENT_APPEND| S2_Doc["Stage 2: WorkspaceIngest Parser"]
    Router -->|COMPOUND| S2_Comp["Stage 2: CompoundPlan Parser"]
    Router -->|ROLLBACK| S2_Roll["Stage 2: RollbackAnalysis Parser"]
    Router -->|LEARNING / LEETCODE| S2_Lrn["Stage 2: Learning/LeetCode Parser"]
    
    S2_Fin & S2_Task & S2_Action & S2_Batch & S2_Doc & S2_Comp & S2_Roll & S2_Lrn --> Permission{"4. Dispatch Permission Gate"}
    Permission -->|Allowed| Exec["5. Polymorphic Module Handler Execution"]
    Permission -->|Forbidden (Motion persona mutation)| Reject["Reject with Read-Only Error"]
    
    Exec --> Audit["6. Audit Token & Reversible Mutation Logging"]
    Audit --> Format["7. Response Formulation & Reply Dispatch"]
```

---

## 2. Stage 1: Module Classification

Stage 1 is a low-latency LLM invocation that classifies the incoming message into exactly one of 15 canonical execution modules:

```python
class ModuleEnum(str, Enum):
    TASKS = "TASKS"
    TASK_ACTION = "TASK_ACTION"
    BATCH_TASK_ACTION = "BATCH_TASK_ACTION"
    DOCUMENT_APPEND = "DOCUMENT_APPEND"
    MEMORY_CONTROL = "MEMORY_CONTROL"
    MIND = "MIND"
    LEARNING = "LEARNING"
    LEETCODE = "LEETCODE"
    SEARCH = "SEARCH"
    DIGEST = "DIGEST"
    MOTION = "MOTION"
    EXECUTIVE = "EXECUTIVE"
    ROLLBACK = "ROLLBACK"
    COMPOUND = "COMPOUND"
    FINANCES = "FINANCES"
```

### Why Stage 1 Exists:
1. **Token Efficiency**: Stage 1 prompts only contain lightweight module definitions (~350 tokens).
2. **Specialized Stage 2 Context**: Once classified, Stage 2 receives a dedicated prompt loaded with schema constraints, enum values, and domain examples specific to that module.
3. **Escalation & Compound Detection**: If a message contains multiple actions (e.g., *"archive that task and put this in reading list"*), Stage 1 classifies it as `COMPOUND`, routing it to the multi-step planner.

---

## 3. Stage 2: Schema Extraction & Validation

In Stage 2, Gemini is constrained to return structured JSON matching a Pydantic model. If the model produces invalid JSON or fails schema validation, the pipeline attempts an automated repair retry before falling back to safe defaults.

### Primary Stage 2 Schemas:

| Module | Pydantic Schema | Key Extracted Fields |
| :--- | :--- | :--- |
| `FINANCES` | `FinanceActionAnalysis` | `action`, `item_or_merchant`, `amount`, `currency`, `account`, `split_details` |
| `TASKS` | `TaskAnalysis` | `intent`, `title`, `priority`, `tag`, `due_date`, `description` |
| `TASK_ACTION` | `TaskActionAnalysis` | `action`, `target_task_title`, `new_due_date_iso`, `new_status_name` |
| `BATCH_TASK_ACTION` | `BatchTaskActionAnalysis` | `action`, `tag_filter`, `priority_filter`, `target_query`, `new_due_date_iso` |
| `DOCUMENT_APPEND` | `WorkspaceIngestAnalysis` | `target_name`, `items`, `content_to_append`, `block_type` |
| `COMPOUND` | `CompoundPlan` | `steps: List[CompoundAction]` (ordered sequence of atomic operations) |
| `ROLLBACK` | `RollbackAnalysis` | `command`, `target_mutation_id`, `correction_instruction`, `new_target_title` |
| `MEMORY_CONTROL` | `MemoryGovernanceAnalysis` | `command`, `target_entity`, `new_state_summary` |

---

## 4. Dispatch-Layer Permission Enforcement

To maintain strict separation between strategy and execution, tool permissions are enforced in code at the dispatch layer, rather than relying on LLM self-policing:

```mermaid
graph TD
    Invocation["Handler Invocation"] --> CheckPersona{"Active Persona?"}
    CheckPersona -->|"@motion" (Strategic Mentor)| StratCheck{"Attempting Mutation?"}
    StratCheck -->|Read DB / Logs / Calendar| Allow["Execute Read"]
    StratCheck -->|Create Task / Write Notion / Post Txn| Block["DISPATCH ERROR: Forbidden Tool for Motion Persona"]
    
    CheckPersona -->|Default Ocean Persona| ExecCheck{"Check Invariant Pipeline"}
    ExecCheck --> Allow
```

---

## 5. Transaction Recovery & Audit Tokens

Every successful mutation records a `MutationRecord` in `app/rollback_service.py`:
- Unique `mutation_id` (UUID).
- `action_type` (e.g., `CREATE_TASK`, `POST_TRANSACTION`, `APPEND_BLOCKS`).
- `rollback_payload` (e.g., Notion page ID to delete, SQLite journal ID to void).
- `timestamp`.

When the user says `"undo"` or `"revert"`, Ocean inspects the most recent `MutationRecord`, executes the inverse operation, and restores previous state.
