# 🌊 Ocean — The Intelligent Life, Study, Research & Strategic Second-Brain Operating System

[![Python 3.11+](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)](https://fastapi.tiangolo.com/)
[![Gemini 2.5/3.5](https://img.shields.io/badge/Google%20Gemini-Flash%20%7C%20Vision%20%7C%20Grounding-8E7CC3.svg)](https://ai.google.dev/)
[![WhatsApp Cloud API](https://img.shields.io/badge/WhatsApp-Cloud%20API-25D366.svg)](https://developers.facebook.com/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot%20API-2CA5E0.svg)](https://core.telegram.org/bots/api)
[![Notion API](https://img.shields.io/badge/Notion-Workspace%20OS-000000.svg)](https://developers.notion.com/)
[![Motion v3](https://img.shields.io/badge/Motion-v3%20Strategic%20Mentor-FF6F00.svg)](docs/motion_v3_spec.md)
[![Finances 2.0](https://img.shields.io/badge/Finances-2.0%20Double--Entry%20OS-00C853.svg)](app/finance/)
[![Tests](https://img.shields.io/badge/tests-315%20passed-success.svg)](https://pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> *"A $0/month context-aware, multimodal second brain, double-entry financial operating system, and proactive strategic intelligence mentor powered by Google Gemini 2.5/3.5, Ocean Motion v3, WhatsApp Cloud API, Telegram Bot, GitHub Actions, SQLite, and Notion."*

---

## ⚡ What is Ocean?

**Ocean** is an autonomous, context-aware AI operating system designed to manage your life, academic curriculum, research roadmaps, personal finances, coding practice, and second-brain knowledge base directly from **WhatsApp** and **Telegram**.

Instead of wrestling with mobile Notion interfaces or manual spreadsheets, you communicate with Ocean in natural human language: drop links, snap whiteboard diagrams and receipts, review LeetCode algorithms automatically from GitHub pushes, track finances via a mathematically rigorous double-entry accounting engine, govern long-term memory, undo accidental mutations with 0ms latency, and consult **Motion** for high-leverage strategic trajectory mentorship.

Ocean operates with a **Tri-Persona Architecture**:
1. **🌊 Ocean Core (Execution Engine)**: Fast-path task management, dynamic workspace hierarchy traversal, deep block content reading, curriculum compiler, second-brain search, 1-tap URL digestion, multimodal vision, daily reflections, Substack drafting, and atomic transaction rollbacks.
2. **🧭 Ocean Motion (Strategic Mentorship Persona — v1 → v3)**: Strategic reasoning, multi-window evidence ingestion, strategic drift detection, critical path milestone DAGs, predictive scenario forecasting, cognitive sustainability & burnout monitoring, Socratic pre-mortem dialogue, and autonomous weekly executive briefings.
3. **💰 Finances 2.0 (Double-Entry Financial Operating System)**: Pure double-entry general ledger with zero stored balances, discrete event-driven cash flow simulation, Splitwise-style greedy roommate debt simplifier, perceptual receipt image hashing, dedicated natural-language query engine, and explainable prioritized proactive advisory.

---

## 🌟 System Architecture & Tri-Persona Model

```
 ┌───────────────────────────┐         ┌─────────────────────────────────────────────────────────────┐
 │ WhatsApp (Meta Cloud API) │──┐      │                     FastAPI Webhook Server                  │
 └───────────────────────────┘  │      │                   (Hosted 24/7 on Render)                   │
 ┌───────────────────────────┐  │      │                                                             │
 │ Telegram Bot API          │──┼─────▶│  ┌────────────────────────────────────────────────────────┐  │
 └───────────────────────────┘  │      │  │                     Persona Router                     │  │
 ┌───────────────────────────┐  │      │  └───────────┬──────────────┬──────────────┬──────────────┘  │
 │ GitHub Push (LeetHub)     │──┤      │              │              │              │                 │
 └───────────────────────────┘  │      │              ▼              ▼              ▼                 │
 ┌───────────────────────────┐  │      │      ┌───────────────┐┌────────────┐┌────────────────┐      │
 │ REST API (/motion/*)      │──┘      │      │  🌊 Ocean     ││ 💰 Finance ││  🧭 Motion v3  │      │
 └───────────────────────────┘         │      │  (Execution)  ││ (Accounting)││  (Strategy)    │      │
                                       │      └───────┬───────┘└──────┬─────┘└────────┬───────┘      │
                                       │              │               │               │              │
                                       │  ┌───────────┴───────────────┴───────────────┴───────────┐  │
                                       │  │ • 2-Stage Gemini Routing   • SQLite Single Record DB  │  │
                                       │  │ • Fast-Paths (0ms Latency) • 3-Tier Matcher & Rollback│  │
                                       │  │ • Dynamic Schema Engine    • Async Background Pipeline│  │
                                       │  └───────────────────────────┬───────────────────────────┘  │
                                       └──────────────────────────────┼──────────────────────────────┘
                                                                      │
                                       ┌──────────────────────────────┴──────────────────────────────┐
                                       ▼                                                             ▼
                        ┌──────────────────────────────┐                            ┌────────────────────────────────┐
                        │       Notion Workspace       │                            │  Proactive Dispatch & Outbound │
                        │ • Tasks Tracker DB           │                            │ • WhatsApp 24h Template Outbound│
                        │ • Dynamic Workspace Hierarchy│                            │ • Telegram Scheduled Digests   │
                        │ • Subjects & Resources DB    │                            │ • Weekly Velocity Reviews      │
                        │ • Substack & Ramblings DB    │                            │ • Financial Runway Alerts      │
                        │ • Transactions & Budgets DB  │                            │ • Daily Deadlines & Reminders  │
                        │ • LeetCode Log DB            │                            │ • Nightly Duplicate Detection  │
                        └──────────────────────────────┘                            └────────────────────────────────┘
```

---

## 🌟 Superpowers & Modules

### 💰 Part A: Finances 2.0 — Pure Double-Entry Personal Finance OS

Finances 2.0 transforms Ocean from an expense logger into a mathematically grounded **Financial Operating System**:

```
                              ┌───────────────────────────┐
                              │     💰 Finances 2.0 OS    │
                              └─────────────┬─────────────┘
                                            │
   ┌───────────────────┬────────────────────┼────────────────────┬───────────────────┐
   ▼                   ▼                    ▼                    ▼                   ▼
⚖️ DOUBLE-ENTRY CORE   🔮 DISCRETE FORECAST 🤝 DEBT SIMPLIFIER   🔍 QUERY & ADVISOR  📸 RECEIPT VISION
• Zero stored balances • Day-by-day replay  • Greedy net matching• NL query engine    • 64-bit dHash
• v_account_balances   • Fixed commitments  • Splitwise algorithm• Anomaly detection • Multi-signal guard
• Strict Dr == Cr      • 60d variable burn  • Minimized transfers• Habit memory decay• Auto deduplication
• Net worth invariant  • Runway days to $0  • Circular clearing  • Severity ranking  • Safe Human-in-Loop
```

* **Pure Double-Entry General Ledger (`app/finance/ledger.py`)**: Authoritative SQLite database (`data/ocean_finances.db`) with zero stored account balances. All balances are dynamically calculated on-demand via the SQL View `v_account_balances` ($\sum \text{Dr} - \sum \text{Cr}$). Enforces strict debit/credit parity ($\sum \text{Dr} == \sum \text{Cr}$), atomic transactions, deterministic 24-character SHA-256 idempotency gates, and audit-logged void reversals.
* **Discrete Event-Driven Cash Flow Simulation (`app/finance/forecast_service.py`)**: Replaces static averages with a chronological event simulator replaying recurring subscriptions, graduate stipends on the 1st/15th, credit card statement due dates, and 60-day baseline variable burn. Calculates exact runway days until $0.00 and flags low cash crunch points.
* **Simplified Roommate Debt Engine (`app/finance/debt_engine.py`)**: Computes multi-party net balances ($N_i = \text{Paid} - \text{Owed}$) and executes a Splitwise-style greedy debtor-creditor matching algorithm that mathematically minimizes the number of settlement transactions.
* **Merchant Normalization & Temporal Habit Memory (`app/finance/merchant_service.py`)**: Normalizes messy payment processor strings (`SQ *`, `TST *`, `AMZN MKTPLACE`, `WM SUPERCENTER`) to clean merchant entities with persistent category memory governed by exponential confidence decay ($e^{-\lambda \cdot \Delta t}$).
* **Perceptual Image Hashing & Safe Human-in-the-Loop (`app/finance/receipt_service.py`)**: 64-bit difference hashing (dHash) prevents duplicate receipt logging across image compressions, paired with multi-signal confirmation guardrails for high outlays ($> \$150$), low OCR confidence ($< 85\%$), or arithmetic discrepancies.
* **Dedicated Financial Query Layer (`app/finance/query_service.py`)**: Answers natural language and structured financial questions (*"How much did I spend at Costco this year?"*, *"Show expenses above $100"*, *"Explain my runway"*).
* **Explainable Prioritized Proactive Advisory (`app/finance/advisory_service.py`)**: Generates severity-ranked financial insights (`CRITICAL` > `HIGH` > `MEDIUM` > `FYI`) with habit memory and statistical anomaly detection.

---

### 🧭 Part B: Ocean Motion — Autonomous Strategic Mentorship (v1 → v3)

Motion is a strategic mentor embedded inside Ocean. It operates under strict invariants: **Motion owns strategy, Ocean owns execution**. Motion reasons from structured models and never mutates Notion.

```
                              ┌───────────────────────────┐
                              │      🧭 Ocean Motion      │
                              └─────────────┬─────────────┘
                                            │
   ┌───────────────────┬────────────────────┼────────────────────┬───────────────────┐
   ▼                   ▼                    ▼                    ▼                   ▼
📊 EVIDENCE & DRIFT    🔮 SCENARIO FORECAST ⚡ COGNITIVE ENERGY  🗺️ CRITICAL PATH    🏛️ SOCRATIC MENTOR
• Auto ingestion      • "What-if" simulator• FatigueRiskScore   • Milestone DAG     • Pre-mortem dialogue
• 3d/7d/14d synthesis • Timeline shifts    • Flow-vs-thrash ratio• Longest path      • Assumption inversion
• Alignment Index %   • Historical velocity• Consecutive load   • Bottleneck alerts • Executive briefing
• Multi-hop attribution• Capacity modeling • Burnout alerts     • Negative variance • Trajectory proposal
```

* **Automated Evidence Ingestion & Synthesis Engine (`app/motion/ingestion.py`, `app/motion/synthesis.py`)**: Asynchronously converts completed tasks, LeetCode practices, study logs, and daily logs into atomic evidence without manual daily triggers. Automatically aggregates across 3-day, 7-day, and 14-day sliding windows into grounded observations and confidence-scored conclusions (`LOW`, `MEDIUM`, `HIGH`).
* **Strategic Drift & Trend Detection (`app/motion/drift_detector.py`)**: Compares real-world effort against declared Strategic Initiatives and Trajectory. Computes a **Strategic Alignment Index (0–100%)**, tracks velocity vectors, and flags neglected initiatives ($0\text{ hours}$ in $\ge 7\text{ days}$) or runaway secondary distractions ($>30\%$ time on unaligned items).
* **Predictive Trajectory Forecaster & Scenario Simulator (`app/motion/forecaster.py`)**: Evaluates hypothetical time reallocations (e.g. `motion: scenario shift 5h from projects to leetcode`). Projects updated milestone completion dates, computes expected Strategic Alignment impacts, and calculates trade-off matrices.
* **Cognitive Energy & Fatigue Monitor (`app/motion/energy_monitor.py`)**: Monitors activity dynamics, consecutive high-intensity days, and session distributions to calculate `FatigueRiskScore` (0–100%), `FlowVsThrashRatio`, and `BurnoutRiskLevel` (`LOW`, `ELEVATED`, `HIGH`, `CRITICAL`) to recommend timely decompression buffers.
* **Initiative Milestones & Critical Path Engine (`app/motion/milestones.py`)**: Constructs dependency Directed Acyclic Graphs (DAGs) across initiatives, computes the critical path determining completion timelines, and alerts on bottleneck milestones with negative velocity variance.
* **Socratic Mentorship & Pre-Mortem Dialogue (`app/motion/socratic.py`)**: Extracts unproven strategic assumptions and runs prospective hindsight failure simulations (*"Imagine it is 6 months from now and this failed. What went wrong?"*) to surface second-order risks.
* **Autonomous Executive Briefing Generator (`app/motion/executive_briefing.py`)**: Synthesizes alignment indices, velocity gauges, critical path statuses, top strategic bottlenecks, and one-click trajectory calibrations into an executive Sunday briefing.
* **Multi-Hop Causal Attribution ("Why Do I Believe This?") (`app/motion/attribution.py`)**: Deep graph traversal from recommendations down through conclusions, observations, and raw evidence items with clickable Notion page citations.

---

### 🌊 Part C: Ocean Core — Execution, Workflows & Knowledge Management

```
                              ┌───────────────────────────┐
                              │     🌊 Ocean Core v3.3    │
                              └─────────────┬─────────────┘
                                            │
   ┌───────────────────┬────────────────────┼────────────────────┬───────────────────┐
   ▼                   ▼                    ▼                    ▼                   ▼
📂 WORKSPACE EXPLORER  🔄 0ms ROLLBACK & TX 🧠 KNOWLEDGE GRAPH   💻 LEETCODE ENGINE  🏛️ GROUNDED STUDY
• Hierarchy tree graph• Instant undo / revert• SQLite entity DB  • LeetHub GitHub hook• Clickable syllabus
• Deep block QA       • Compound rerouting • Lifecycle states   • NeetCode 150/250  • 3-way DB sync
• Breadcrumbs & search• Mutation audit log • 'forget' / 'update'• GraphQL metadata  • Progress bar sync
• Table & list parsing• Property restoration• Notion Graph Sync  • Spaced repetition • ArXiv / Doc citation
```

* **Dynamic Workspace Hierarchy & Folder Explorer (`app/workspace_service.py`)**: Crawls and caches the entire Notion workspace tree without hardcoded IDs. Resolves live breadcrumb paths (e.g. `Home > Notes > Subpage`), explores container folders (*"what's in my notes?"*), and provides non-destructive page archival guidance.
* **Deep Document Inspection & Grounded Block QA (`app/workspace_service.py`)**: Recursively extracts child blocks (paragraphs, bullet lists, tables, numbered items, and to-dos) from any standalone Notion document to synthesize detailed, grounded answers with exact line items and figures.
* **Autonomous Rollback & Transaction Recovery (`app/rollback_service.py`)**: Tracks atomic workspace mutations with instant 0ms fast-path undo (*"undo"*, *"revert"*, *"cancel last action"*). Supports compound corrective rerouting (e.g. *"no, delete those two tasks and put it in reading list"*).
* **Compound Intent Multi-Step Execution (`app/compound_service.py`)**: Executes multi-action commands in a single message (e.g. *"archive all Read & Annotate tasks, set X to high priority, and move these books to reading list"*) via sequential atomic dispatch with a collated status report.
* **3-Tier Entity Resolution & Disambiguation Menus (`app/matcher.py`)**: RapidFuzz lexical matching $\rightarrow$ SentenceTransformer MiniLM semantic embeddings $\rightarrow$ interactive numbered disambiguation menus (1, 2, 3) with stateful conversational memory.
* **Persistent Knowledge Graph & Memory Governance (`app/graph_memory_service.py`)**: SQLite-backed entity-relation graph (`data/ocean_graph.db`) with node lifecycle management (`ACTIVE`, `SUPERSEDED`, `COMPLETED`, `DEPRECATED`), conversational memory commands (*"forget"*, *"update memory"*, *"inspect memory"*), and automatic Notion graph sync.
* **Dynamic Notion Schema Introspection & Polymorphic Adapters (`app/notion_schema_engine.py`)**: Self-discovering database property engine supporting Title, RichText, Select, MultiSelect, Status, Date, Checkbox, Number, URL, Email, and Phone adapters without brittle hardcoded schemas.
* **Intelligent LeetCode Engine with NeetCode 150/250 (`app/leetcode_service.py`)**: Automatically reviews solutions from GitHub LeetHub webhook pushes (`POST /webhook/github`), queries the LeetCode GraphQL API, classifies into NeetCode 150/250 tracks across 18 algorithmic categories, generates $O(N)$ complexity breakdowns and edge-case interview challenges, and manages spaced repetition.
* **Curriculum Compiler & Grounding Engine (`app/learning_service.py`)**: Generates structured study plans with embedded clickable paper, documentation, and video links, synchronizing `Subjects`, `Resources`, and `Tasks Tracker` with a visual `% Completed` progress bar.
* **Sunday Evening Life, Study & Financial Velocity Digest (`app/weekly_digest_service.py`)**: Tracks 7-day velocity, tasks completed vs carried over, financial spending overview, roadmaps advanced, and LeetCode problems solved. Synthesizes a momentum score (0-100), logs a formatted Notion review page, and dispatches an executive digest to WhatsApp and Telegram.
* **1-Tap URL "Drop & Digest" (`app/url_digest_service.py`)**: Send any link (ArXiv paper, GitHub repo, Substack article, blog post, or YouTube video) with zero prompt to extract core essence, practical implications, and auto-log to Notion with domain tags.
* **Multimodal Vision & Whiteboard Capture (`app/media_service.py`)**: Ingests photos of whiteboard architecture diagrams, handwritten notes, code screenshots, receipts, or official documents directly in WhatsApp and Telegram, routing them to Daily Logs, Financial Ledger, or Tasks.
* **Substack Drafts, Ramblings & Daily Reflections (`app/module_handlers.py`)**: Formats long-form thoughts into Substack-ready drafts with core thesis extraction, captures unformatted reflections, and logs daily check-ins.
* **Proactive WhatsApp & Telegram Outbound Engine (`app/notifier.py`, `app/whatsapp_client.py`)**: Dispatches outbound task reminders and velocity digests. Outside Meta's 24-hour service window, Ocean automatically falls back to an approved `ocean_notification` **Utility Template** for $0.

---

## 📁 Repository Architecture

```
notion-assistant/
├── app/
│   ├── main.py                   # FastAPI application entrypoint & webhook router
│   ├── dispatcher.py             # Unified message & module action dispatcher
│   ├── parsers.py                # 2-stage Gemini intent classifier & schema parsers
│   ├── schemas.py                # Pydantic schemas for structured LLM validation
│   ├── module_handlers.py        # Polymorphic module execution handlers
│   ├── finance_service.py        # Unified financial orchestrator & backward-compatible facade
│   ├── workspace_service.py      # Dynamic hierarchy crawler & deep block QA
│   ├── rollback_service.py       # Autonomous transaction rollback & correction
│   ├── compound_service.py       # Multi-step compound intent execution engine
│   ├── graph_memory_service.py   # SQLite knowledge graph & memory governance
│   ├── notion_schema_engine.py   # Notion database schema introspection & adapters
│   ├── matcher.py                # 3-tier entity resolution (RapidFuzz + MiniLM)
│   ├── tag_directory.py          # Unified tag metadata & database registry
│   ├── task_action_service.py    # Single & batch task lifecycle manager
│   ├── leetcode_service.py       # LeetCode GraphQL, NeetCode & code review engine
│   ├── neetcode_data.py          # NeetCode 150/250 problem catalog & category mappings
│   ├── learning_service.py       # Grounded curriculum compiler & syllabus generator
│   ├── weekly_digest_service.py  # Weekly life, study & financial velocity review pipeline
│   ├── search_service.py         # Second-brain workspace search & retrieval
│   ├── url_digest_service.py     # 1-tap URL scraper & synthesis engine
│   ├── media_service.py          # Multimodal Gemini Vision photo & receipt pipeline
│   ├── memory.py                 # Sliding-window conversational memory buffer
│   ├── notion_client.py          # Resilient Notion API client with exponential backoff
│   ├── notion_utils.py           # Notion block builders & markdown sanitizers
│   ├── whatsapp_client.py        # WhatsApp Cloud API & 24h template client
│   ├── telegram_client.py        # Telegram Bot API client
│   ├── notifier.py               # Dual-channel notification broadcaster
│   ├── ai.py                     # Google Gemini AI client factory & structured output
│   ├── config.py                 # Fail-fast environment configuration
│   ├── finance/                  # 💰 Finances 2.0 Double-Entry Core Subsystem
│   │   ├── __init__.py           # Package exports & public API
│   │   ├── models.py             # Double-entry, posting, forecast & advisory Pydantic schemas
│   │   ├── ledger.py             # SQLite double-entry engine, dynamic views & migration runner
│   │   ├── merchant_service.py   # Merchant normalizer & alias memory with exponential decay
│   │   ├── credit_service.py     # Credit card lifecycle, utilization % & threshold alerts
│   │   ├── budget_service.py     # Category envelope budgeting & daily burn pacing
│   │   ├── forecast_service.py   # Discrete event timeline simulator & runway forecaster
│   │   ├── debt_engine.py        # Splitwise-style greedy roommate settlement engine
│   │   ├── receipt_service.py    # 64-bit dHash perceptual hashing & confirmation heuristics
│   │   ├── query_service.py      # Dedicated natural language financial query engine
│   │   ├── advisory_service.py   # Explainable prioritized proactive financial advisor
│   │   └── sync_service.py       # Asynchronous one-way Notion rollup synchronization
│   └── motion/                   # 🧭 Ocean Motion Strategic Mentorship Subsystem (v1 → v3)
│       ├── __init__.py           # Subsystem initialization & package exports
│       ├── router.py             # Persona router (@motion vs execution)
│       ├── api.py                # Motion REST API router (/motion/*)
│       ├── spec.py               # Core persona specifications & invariants
│       ├── schemas.py            # Motion Pydantic data models & state structures
│       ├── storage.py            # Atomic JSON persistence & transaction manager
│       ├── strategic_model.py    # Strategic Model service (Identity, Trajectory, Initiatives)
│       ├── ingestion.py          # Automated background evidence ingestion engine
│       ├── synthesis.py          # Multi-window observation & hypothesis engine
│       ├── drift_detector.py     # Strategic drift & alignment index detector
│       ├── forecaster.py         # Predictive trajectory forecaster & scenario simulator
│       ├── energy_monitor.py     # Cognitive energy, fatigue & sustainability monitor
│       ├── milestones.py         # Initiative milestones & critical path DAG engine
│       ├── socratic.py           # Socratic mentorship & pre-mortem dialogue
│       ├── executive_briefing.py # Autonomous executive Sunday briefing generator
│       ├── attribution.py        # Multi-hop causal attribution engine ("Why do I believe this?")
│       ├── accountability.py     # Decision journal & human override monitor
│       ├── mentorship_service.py # Strategic consultation coordinator
│       ├── retrieval.py          # Semantic strategic context retriever
│       └── permissions.py        # Tool permission enforcer (read-only strategy)
├── cron/
│   ├── check_reminders.py        # Morning deadline check & task digest
│   ├── cleanup_leetcode.py       # Spaced repetition practice status cleaner
│   ├── find_duplicates.py        # Hybrid fuzzy duplicate audit & cleanup reporter
│   └── weekly_digest.py          # Automated Sunday velocity digest runner
├── scripts/
│   ├── audit_database_ids.py     # Notion database ID auditor & validator
│   ├── populate_cs_papers.py     # Canonical CS research papers seeder
│   └── subscribe_waba.py         # WhatsApp Business Account webhook subscriber
├── docs/
│   ├── ocean_motion_spec.md      # Ocean Motion v1 foundation specification
│   ├── motion_v2_spec.md         # Motion v2 automated evidence & drift specification
│   └── motion_v3_spec.md         # Motion v3 predictive trajectory & Socratic spec
├── tests/                        # Comprehensive test suite (315 unit, integration & invariant tests)
├── .github/workflows/
│   ├── ci.yml                    # Automated GitHub Actions test runner
│   ├── reminders.yml             # Scheduled daily morning reminder cron
│   └── keep_alive.yml            # Web service keep-alive pinger
├── requirements.txt              # Production Python dependencies
├── pyproject.toml                # Build system & pytest configuration
└── Procfile                      # Web process definition
```

---

## 💬 Conversational Syntax & Examples

### 1. Finances 2.0 (Double-Entry Core & Proactive Advisory)
* `"spent $45 at Stop & Shop on groceries using Chase"` $\rightarrow$ Posts balanced double-entry transaction.
* `"dinner was $90 with Rehan and Alex, I paid with Discover"` $\rightarrow$ Automatically splits 3-ways, debts Alex and Rehan, and records payment.
* `"Rehan paid me back $30"` $\rightarrow$ Clears roommate receivable and credits Checking.
* `"transferred $500 from Chase to Forex card"` $\rightarrow$ Internal transfer preserving Net Worth.
* `"How much did I spend at Costco this year?"` $\rightarrow$ Dedicated merchant analytics.
* `"Show all expenses above $100"` $\rightarrow$ Threshold expense filter.
* `"Why is my runway shorter?"` / `"Explain my runway"` $\rightarrow$ Step-by-step cash flow trajectory explanation.
* Snap a receipt photo $\rightarrow$ OCR extraction, 64-bit dHash deduplication, and automated posting.

### 2. Fast-Paths & Tasks
* `"today"` $\rightarrow$ Instant listing of today's tasks (0ms LLM latency).
* `"Add high priority task: Submit CICS scholarship app due Friday #Schoolwork"`
* `"What are my high priority tasks?"` followed by `"others?"` $\rightarrow$ Paginated pending tasks.
* `"Mark Berkshire Dining done"` $\rightarrow$ Completes task and returns direct Notion URL.
* `"Postpone all UMass tasks by 3 days"` $\rightarrow$ Batch due date adjustment.

### 3. Autonomous Rollback & Compound Corrections
* `"undo"` / `"revert"` / `"cancel last action"` $\rightarrow$ Instantly reverts last mutation (0ms LLM latency).
* `"no, delete those two tasks and put it in reading list"` $\rightarrow$ Deletes created tasks and reroutes items to Reading List in a single atomic transaction.
* `"archive all Read & Annotate tasks, set X to high priority, and move these books to reading list"` $\rightarrow$ Multi-step compound execution.

### 4. Dynamic Folder Explorer & Block QA
* `"What's in my notes folder?"` $\rightarrow$ Lists child pages with breadcrumb paths and URLs.
* `"What's in that year one budget?"` $\rightarrow$ Deeply extracts block contents and synthesizes exact line items.
* `"Send finances to archive"` $\rightarrow$ Non-destructive archival guidance.

### 5. Memory Governance & Knowledge Graph
* `"Forget grad school application notes"` $\rightarrow$ Soft-deletes matching knowledge graph entities.
* `"Update memory: I started my MSCS at UMass"` $\rightarrow$ Supersedes outdated nodes and creates active records.
* `"What do you remember about UMass?"` $\rightarrow$ Displays active entities and relationships.

### 6. Learning, Research & URLs
* `"Build study plan for Mixture of Experts architecture"` $\rightarrow$ Compiles complete syllabus with clickable papers and synchronizes Notion databases.
* Send `https://arxiv.org/abs/2401.xxxxx` $\rightarrow$ Instant "Drop & Digest" summary and domain tagging.

### 7. LeetCode & Code Review
* Push solution via LeetHub $\rightarrow$ Automatic review, NeetCode classification, complexity analysis, and spaced repetition scheduling.
* `"Review LeetCode #206 Reverse Linked List"` $\rightarrow$ On-demand review and challenge question generation.

### 8. Strategic Mentorship (Motion)
* `"@motion evaluate my trajectory"` $\rightarrow$ Deep strategic assessment.
* `"motion: scenario shift 5h from projects to leetcode"` $\rightarrow$ Predictive trajectory simulation with milestone impacts.
* `"motion: energy"` $\rightarrow$ Cognitive load and fatigue assessment.
* `"motion: critical-path"` $\rightarrow$ Milestone dependency graph and blocker alerts.
* `"motion: pre-mortem MSCS thesis"` $\rightarrow$ Socratic assumption inversion and failure simulation.
* `"motion: briefing"` $\rightarrow$ Autonomous executive weekly briefing.

---

## 🚀 Quickstart & Setup

### 1. Clone & Install
```bash
git clone https://github.com/RohanMali2003/notion-assistant.git
cd notion-assistant

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
Create a `.env` file in the project root:

```env
# --- Notion Credentials & Database IDs ---
NOTION_TOKEN=secret_your_notion_integration_token
NOTION_DATABASE_ID=your_tasks_database_id
NOTION_TASKS_DB_ID=your_tasks_database_id
NOTION_SUBJECTS_DB_ID=your_subjects_database_id
NOTION_RESOURCES_DB_ID=your_resources_database_id
NOTION_SUBSTACK_ID=your_substack_database_id
NOTION_RAMBLINGS_ID=your_ramblings_database_id
NOTION_DAILY_LOGS_ID=your_daily_logs_database_id
NOTION_LEETCODE_LOG_DB_ID=your_leetcode_database_id

# --- Google Gemini AI ---
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

# --- WhatsApp Cloud API ---
WHATSAPP_TOKEN=your_meta_system_user_token
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id
WHATSAPP_VERIFY_TOKEN=your_custom_webhook_verify_token
WHATSAPP_API_URL=https://graph.facebook.com/v20.0

# --- Telegram Bot API ---
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
TELEGRAM_WEBHOOK_SECRET=your_telegram_secret_token

# --- GitHub Integration (LeetHub) ---
GITHUB_PAT=your_github_personal_access_token
GITHUB_LEETHUB_REPO=your_username/leetcode-solutions

# --- App Settings ---
APP_ENV=production
PORT=8000
MOTION_DATA_DIR=data/motion
FINANCE_DATA_DIR=data
DEFAULT_USD_INR_FX_RATE=87.0
```

### 3. Run Locally
```bash
uvicorn app.main:app --reload --port 8000
```

### 4. Run Test Suite
```bash
# Run unit, integration & financial invariant tests (315 tests)
pytest -v
```

---

## 🧪 Maintenance & Cron Scripts

Trigger any maintenance pipeline locally:

```bash
# Run Sunday evening Life, Study & Financial Velocity digest
python cron/weekly_digest.py

# Run morning deadline check & task reminder
python cron/check_reminders.py

# Run LeetCode spaced repetition status cleaner
python cron/cleanup_leetcode.py

# Run fuzzy duplicate detection audit
python cron/find_duplicates.py

# Audit & validate configured Notion database IDs
python scripts/audit_database_ids.py
```

---

## 💰 The $0/Month Stack

| Component | Provider | Tier | Cost |
| :--- | :--- | :--- | :--- |
| **Messaging (WhatsApp)** | Meta WhatsApp Cloud API | Free Tier (1,000 service convs/mo + utility template fallback) | **$0.00** |
| **Messaging (Telegram)** | Telegram Bot API | Unlimited Free Tier | **$0.00** |
| **Compute / API Server** | Render Web Service | Free Instance Tier | **$0.00** |
| **Intelligence** | Google AI Studio (Gemini 2.5 / 3.5) | Free Tier (1M TPM / 15 RPM) | **$0.00** |
| **Database & Second Brain** | Notion Official API | Free Integration Tier | **$0.00** |
| **Accounting, Knowledge Graph & Motion** | Local SQLite & JSON Stores | Embedded on-disk ACID databases | **$0.00** |
| **Proactive Cron Jobs** | GitHub Actions | 2,000 free workflow minutes/month | **$0.00** |
| **Total** | | | **$0.00 / month** |

---

## 📜 License
Distributed under the **MIT License**. See `LICENSE` for more details.

---

<p align="center">
  <b>Ocean</b> — Crafted with ❤️ by <a href="https://github.com/RohanMali2003">Rohan Mali</a> & powered by Google Gemini.
</p>
