# Engineering: Repository Structure

A technical breakdown of Ocean's repository layout, package boundaries, module dependency graph, and architectural constraints.

---

## 1. Directory Tree

```
notion-assistant/
├── app/                         # Core application package
│   ├── main.py                  # FastAPI server entrypoint & webhook routing
│   ├── dispatcher.py            # Inbound message & fast-path dispatcher
│   ├── parsers.py               # Two-stage Gemini intent classifiers & Pydantic extractors
│   ├── schemas.py               # Typed Pydantic data schemas & enums
│   ├── module_handlers.py       # Polymorphic domain module handlers
│   ├── config.py                # Fail-fast environment configuration
│   ├── bootstrap.py             # Pre-flight startup checks & schema cache
│   │
│   ├── core/                    # Tier 1 & 2 Core Platform Primitives
│   │   ├── constitution.py      # Tier 1 Strategic Constitution & ratification
│   │   ├── capital.py           # 7-Dimensional Capital Vector & ledger
│   │   ├── portfolio.py         # Tier 2 Strategic Portfolio & drift engine
│   │   ├── event_bus.py         # Asynchronous in-process pub/sub event bus
│   │   ├── state_store.py       # Thread-safe SQLite persistent state store
│   │   ├── web_reader.py        # Centralized URL extraction, link verification & web ingestion
│   │   └── logging.py           # Structured JSON logger & context propagation
│   │
│   ├── executive/               # Tier 3 Executive Advisory Suite
│   │   ├── runtime.py           # Consolidated Executive Runtime (CRM, Decisions, Triage)
│   │   ├── chief_of_staff.py    # Chief of Staff orchestrator & deliberation
│   │   ├── investment_advisor.py# Multi-capital ROI & opportunity cost analysis
│   │   ├── coach.py             # Socratic inquiry & reflection questions
│   │   ├── operations_manager.py# Focus-block scheduling & sprint feasibility
│   │   ├── devils_advocate.py   # Red-team prospective pre-mortem engine
│   │   └── council.py           # Multi-mind council deliberation model
│   │
│   ├── finance/                 # Finances 2.0 Double-Entry Subsystem
│   │   ├── ledger.py            # Authoritative SQLite double-entry ledger & views
│   │   ├── models.py            # Double-entry posting & account schemas
│   │   ├── forecast_service.py  # Discrete event timeline simulator & runway forecaster
│   │   ├── debt_engine.py       # Greedy roommate debt settlement engine
│   │   ├── merchant_service.py  # Merchant normalizer & alias memory with decay
│   │   ├── receipt_service.py   # 64-bit dHash perceptual receipt vision
│   │   └── query_service.py     # Natural language financial query engine
│   │
│   ├── motion/                  # Strategic Mentorship & Ingress Subsystem
│   │   ├── router.py            # Persona router (@motion vs @council vs execution)
│   │   ├── api.py               # Strategic REST API router (/motion/*)
│   │   ├── spec.py              # Persona specifications & tool permissions
│   │   ├── energy_monitor.py    # Cognitive energy, fatigue & sustainability monitor
│   │   ├── milestones.py        # Critical path DAG milestone analyzer
│   │   ├── forecaster.py        # Scenario simulator & velocity projector
│   │   └── socratic.py          # Socratic dialogue & pre-mortem inversion
│   │
│   ├── services (Tier 4 Execution):
│   │   ├── task_action_service.py  # Notion task lifecycle manager
│   │   ├── workspace_service.py    # Dynamic hierarchy crawler & Deep Block QA
│   │   ├── rollback_service.py     # Mutation audit stack & instant undo
│   │   ├── compound_service.py     # Multi-step compound intent engine
│   │   ├── graph_memory_service.py # SQLite Knowledge Graph & memory governance
│   │   ├── search_service.py       # Second Brain cross-database search
│   │   ├── url_digest_service.py   # 1-Tap URL drop & synthesis service
│   │   ├── weekly_digest_service.py# Weekly executive review & briefing compiler
│   │   ├── leetcode_service.py     # LeetCode GraphQL & LeetHub review engine
│   │   ├── learning_service.py     # Grounded study plan compiler
│   │   ├── matcher.py              # 3-Tier entity resolution (RapidFuzz + MiniLM)
│   │   ├── notion_client.py        # Resilient Notion API client with backoff
│   │   ├── notion_utils.py         # Canonical Notion block formatting & math cleaner
│   │   ├── whatsapp_client.py      # WhatsApp Cloud API & 24h template client
│   │   └── telegram_client.py      # Telegram Bot API client
│   │
├── cron/                        # Scheduled Maintenance & Proactive Runners
│   ├── check_reminders.py       # Morning deadline check & task dispatch
│   ├── weekly_digest.py         # Sunday executive briefing generator
│   ├── cleanup_leetcode.py      # Spaced repetition status cleaner
│   └── find_duplicates.py       # Fuzzy duplicate audit & reporter
│
├── scripts/                     # Operational Setup & Audit Utilities
│   ├── audit_database_ids.py    # Notion DB ID validator
│   └── setup_finances_workspace.py # Finances 2.0 schema bootstrapper
│
├── tests/                       # Test Suite (357 unit, integration & invariant tests)
├── docs/                        # Complete System Documentation (Ocean v5.0)
├── requirements.txt             # Production Python dependencies
└── Procfile                     # Web process definition for Render
```

---

## 2. Layering & Dependency Rules

Ocean enforces strict directional dependency constraints:

```mermaid
graph TD
    T1["Tier 1: Core Primitives (app/core/)"]
    T2["Tier 2: Portfolio & Capital (app/core/portfolio.py)"]
    T3["Tier 3: Executive Staff (app/executive/)"]
    T4["Tier 4: Execution Engines & Services (app/finance/, app/services)"]
    Ingress["Ingress & Router (app/main.py, app/dispatcher.py)"]

    Ingress --> T3 & T4
    T3 --> T2
    T2 --> T1
    T4 --> T1
```

- **Rule 1 (Downward Dependencies Only)**: Higher tiers may import from lower tiers; lower tiers **never** import from higher tiers.
- **Rule 2 (Core Primitives Isolation)**: `app/core/` modules must have zero imports from `app/executive/`, `app/finance/`, or domain execution services.
- **Rule 3 (Dispatch Permission Enforcement)**: Strategic personas (`@motion`) are barred at the dispatch layer from calling mutating tools in Tier 4.
