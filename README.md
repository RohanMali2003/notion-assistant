# Ocean Core — Executive Cognitive Operating System

> **"Ocean has only one capability: helping the user make better decisions. Tools are merely ways to observe or change reality."**

---

**Ocean** is an executive cognitive operating system and personal automation platform. It combines conversational intelligence, persistent strategic state, deterministic financial accounting, second-brain knowledge management, and structured decision support into a unified interface across **WhatsApp**, **Telegram**, and **REST APIs**.

Rather than treating modules as isolated silos or relying on rigid routing prompts, Ocean inverts the architecture: **the conversational intelligence is the orchestrator**, cognitive reasoning manages working memory and persistent executive state, and modules are **pure atomic capability tools** that observe or mutate reality.

---

## 1. System Topology & The 5-Step Cognitive Loop

```
                              User Message (WhatsApp / Telegram / API)
                                                │
                                                ▼
                         ┌─────────────────────────────────────────────┐
                         │     Deterministic Fast-Path Interceptor     │ ◄── (0ms Latency: today, undo, mission, menus)
                         └──────────────────────┬──────────────────────┘
                                                │ (Conversational / General Inquiries)
                                                ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                              Ocean Core                                                │
│                                                                                                        │
│   Step 1: BUILD CONTEXT                                                                                │
│   ├─ Working Memory (Ephemeral: active entity, in-progress draft, active workflow, temp assumptions)  │
│   ├─ Executive State (Durable: mission, phase, lead domino, bottleneck, current bet, greatest risk)    │
│   ├─ Attention Manager / Interrupt Controller (Scores 0-100 & determines what deserves interruption)   │
│   └─ Confidence Manager (World model calibration: 0.0-1.0 confidence in runway, mission freshness, etc)│
│                                               │                                                        │
│   Step 2: REASON & REALITY DIFF               ▼                                                        │
│   ├─ Reality Diff: Did reality change? [NO_CHANGE | LEDGER_CHANGE | RELATIONSHIP_CHANGE | HYPOTHESIS] │
│   ├─ Reasoning Mode: [OPERATOR | ANALYST | EXECUTIVE | COACH | DEVIL'S ADVOCATE]                       │
│   └─ Capability Selection: High-level Group -> Atomic Tool Selection                                   │
│                                               │                                                        │
│   Step 3: EXECUTE TOOLS (Pure Contract)       ▼                                                        │
│   └─ Input ──► Validation ──► Mutation (via Repositories) ──► Event (EventBus) ──► Result              │
│                                               │                                                        │
│   Step 4: UPDATE STATE                        ▼                                                        │
│   ├─ Update Ephemeral Working Memory & In-Session Turns                                                │
│   ├─ Update Durable Executive State & Recalibrate Confidence                                           │
│   └─ Recalculate Attention & Interrupt Thresholds                                                      │
│                                               │                                                        │
│   Step 5: RESPOND                             ▼                                                        │
│   └─ Synthesize concise, high-clarity Interactive Card or Text Response                                │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Architecture Subsystems

### A. Context & Memory Layer

#### 1. Ephemeral Working Memory (`app/engine/working_memory.py`)
- Maintains live context within an active session.
- Tracks:
  - `active_entity`: Focus contact or topic (e.g. *"Prof. Berger"*, *"UMass Application"*).
  - `active_draft`: In-progress email, follow-up, or memo.
  - `active_workflow`: Multi-turn confirmation steps (`AWAITING_SCHEDULE`, `AWAITING_DRAFT_ACTION`).
  - `temporary_assumptions`: In-turn hypotheses (e.g. `["Assume ski trip budget is $400"]`).
- Automatically expires and resets upon conversational inactivity.

#### 2. Durable Executive State (`app/engine/executive_state.py`)
- Persistent reality model stored in SQLite table `executive_state`.
- Continuously maintained across turns:
  - `mission`: Today's lead objective.
  - `current_phase`: Current strategic phase (e.g., *"Amherst Relocation & Semester 1 Kickoff"*).
  - `lead_domino`: The single high-leverage action that unblocks everything else.
  - `biggest_bottleneck`: Primary operational or cognitive constraint.
  - `current_bet`: Active strategic hypothesis.
  - `greatest_risk`: Downside risk currently being hedged.
  - `confidence`: Confidence score in current trajectory (0.0 to 1.0).
  - `momentum`: Momentum indicator (`increasing`, `stable`, `stalling`).

#### 3. Attention Manager & Interrupt Controller (`app/engine/attention_manager.py`)
- Functions as an operating system interrupt controller answering: **"What deserves interruption?"**
- Calculates urgency, impact, and time-decay scores (0 to 100):
  - Impending hard deadlines & high-value opportunities $\ge 75 \implies$ **Interruption triggered**.
  - Routine expenses and standard tasks $< 50 \implies$ **Passive recording, no interruption**.

#### 4. Confidence Manager (`app/engine/confidence_manager.py`)
- Calibrates Ocean's confidence in its *world model* facts:
  - **High confidence ($\ge 0.75$)** $\implies$ Ocean acts decisively without unnecessary questions.
  - **Low confidence ($< 0.75$)** $\implies$ Ocean prompts to clarify and recalibrate state.

---

### B. Reasoning Engine & Reality Diff (`app/engine/reasoning_engine.py`)

Every message evaluates whether reality changed:
- **`NO_CHANGE`**: Information retrieval, clarifications, casual greetings.
- **`LEDGER_CHANGE`**: Financial transactions, expenses, cash inflows $\implies$ Mutates ledger.
- **`RELATIONSHIP_CHANGE`**: People met, conversations, networking $\implies$ Indexes graph memory.
- **`HYPOTHESIS_CHANGE`**: Strategic pivots, university/career alternatives $\implies$ Updates executive bets.
- **`STATE_CHANGE`**: Task completions, priority adjustments $\implies$ Updates task states and momentum.

#### Cognitive Reasoning Modes
Ocean automatically adopts the optimal stance:
1. **`OPERATOR`**: Rapid, execution-focused, ultra-concise.
2. **`ANALYST`**: Quantitative rigor, double-entry financial metrics, runway calculations.
3. **`EXECUTIVE`**: Strategic leverage, opportunity costs, 80/20 trade-offs.
4. **`COACH`**: Accountability, momentum, habit adherence, socratic reflection.
5. **`DEVIL'S ADVOCATE`**: Uncovers blind spots, hidden assumptions, and downside risks.

---

### C. Atomic Capability Tools & Repositories (`app/tools/` & `app/repositories/`)

Every tool satisfies the pure contract:
$$\text{Input} \longrightarrow \text{Validation} \longrightarrow \text{Mutation} \longrightarrow \text{Domain Event} \longrightarrow \text{Result}$$

Tools contain zero prompting, zero synthesis, and zero formatting. Storage APIs (Notion, SQLite) are abstracted behind clean Repository interfaces:

| Capability Group | Atomic Capabilities | Repository / Storage |
| :--- | :--- | :--- |
| **`tasks`** | `create_task`, `complete_task`, `get_today_tasks`, `update_task`, `delete_task`, `search_tasks` | `TaskRepository` $\to$ Notion / SQLite |
| **`finance`** | `calculate_runway`, `get_balance_sheet`, `log_expense`, `query_ledger` | `FinanceRepository` $\to$ SQLite Double-Entry |
| **`workspace`** | `search_workspace`, `append_workspace_entry`, `read_workspace_doc` | `WorkspaceRepository` $\to$ Notion Second Brain |
| **`memory`** | `query_graph`, `remember_fact` | `GraphRepository` $\to$ SQLite Graph Store |
| **`learning`** | `build_study_plan`, `review_leetcode_solution` | LeetCode / Curriculum Pipeline |
| **`communications`** | `draft_communication`, `schedule_followup` | Working Memory & Tasks |

---

### D. Deterministic Fast-Paths (0ms LLM Latency)

For speed and rock-solid reliability, deterministic fast-paths bypass LLM reasoning entirely:
- **`today` / `todays tasks`**: Instant Attention Radar with active mission & due tasks.
- **`mission` / `mission: <text>`**: Instant daily mission query or lock.
- **`runway`**: Direct double-entry cash flow & runway computation.
- **`balance sheet`**: Direct balance sheet asset ledger rendering.
- **`undo`**: Immediate 0ms atomic rollback.
- **Interactive Button IDs**: `btn_email`, `btn_schedule_9am`, `btn_dismiss`.
- **Menu Picks**: `1`, `2`, `3`, `choice_0` for fast disambiguation.
- **Raw URLs**: Instant 1-tap link digest pipeline with Gemini.

---

## 3. Asynchronous Event Bus (`app/core/event_bus.py`)

Mutations in capability tools emit strongly typed `DomainEvent` records to an immutable append-only SQLite log (`data/ocean.db`). Subscribers handle secondary side effects asynchronously:
- `TASK_CREATED` / `TASK_COMPLETED` $\longrightarrow$ Graph Memory Indexer & Velocity Digests.
- `FINANCIAL_ENTRY_LOGGED` $\longrightarrow$ Ledger Invariant Verifier & Cash Flow Radar.
- `MEMORY_FACT_STORED` $\longrightarrow$ Graph Entity Linking & Profile Enrichment.

---

## 4. Autonomous Executive Loop (`app/cron/executive_loop.py`)

An autonomous periodic background task monitors reality continuously:
- Scans for expiring deadlines and stale high-value relationships.
- Identifies decaying daily missions (> 7 days without update).
- Automatically elevates items crossing the attention interrupt threshold.

---

## 5. Development & Testing

### Running Tests
Ocean includes a test suite covering the 5-step cognitive pipeline, fast paths, double-entry invariants, and capability tools:

```bash
# Run complete test suite (404 tests)
pytest

# Run core engine tests
pytest tests/test_ocean_core.py tests/test_attention_manager.py tests/test_working_memory.py tests/test_executive_state_engine.py tests/test_capabilities.py
```

### Local Server Launch
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 6. Directory Structure

```
notion-assistant/
├── app/
│   ├── core/                  # Event Bus, Cards, Logging, State Store
│   ├── engine/                # Ocean Core 5-Step Pipeline
│   │   ├── ocean_core.py      # Master Orchestrator
│   │   ├── reasoning_engine.py# Reality Diff & Cognitive Stances
│   │   ├── working_memory.py  # Ephemeral Session Memory
│   │   ├── executive_state.py # Persistent SQLite Reality Model
│   │   ├── attention_manager.py # Interrupt Controller (0-100)
│   │   └── confidence_manager.py # World Model Calibration
│   ├── repositories/          # Decoupled Storage Interfaces
│   │   ├── base.py
│   │   ├── task_repository.py
│   │   ├── workspace_repository.py
│   │   └── finance_repository.py
│   ├── tools/                 # Atomic Capability Tools
│   │   ├── registry.py        # Schema Exporter & Safe Executor
│   │   ├── tasks.py
│   │   ├── finance.py
│   │   ├── workspace.py
│   │   ├── memory.py
│   │   ├── learning.py
│   │   └── communications.py
│   ├── cron/                  # Autonomous Executive Loop
│   ├── dispatcher.py          # Fast-Path Router & Channel Ingress
│   └── main.py                # FastAPI Webhook Endpoints
├── docs/                      # Comprehensive Architecture & ADRs
└── tests/                     # 404 Unit & Integration Tests
```
