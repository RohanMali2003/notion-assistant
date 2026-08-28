# 🌊 Ocean — The Autonomous Personal Executive Organization & Multimodal Second-Brain OS

[![Python 3.11+](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)](https://fastapi.tiangolo.com/)
[![Gemini 2.5/3.5](https://img.shields.io/badge/Google%20Gemini-Flash%20%7C%20Vision%20%7C%20Grounding-8E7CC3.svg)](https://ai.google.dev/)
[![Executive Staff Council](https://img.shields.io/badge/Executive%20Staff-Chief%20of%20Staff%20%2B%204%20Minds-FF6F00.svg)](app/executive/)
[![Finances 2.0](https://img.shields.io/badge/Finances-2.0%20Double--Entry%20OS-00C853.svg)](app/finance/)
[![WhatsApp Cloud API](https://img.shields.io/badge/WhatsApp-Cloud%20API-25D366.svg)](https://developers.facebook.com/)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot%20API-2CA5E0.svg)](https://core.telegram.org/bots/api)
[![Notion API](https://img.shields.io/badge/Notion-Workspace%20OS-000000.svg)](https://developers.notion.com/)
[![Tests](https://img.shields.io/badge/tests-344%20passed-success.svg)](https://pytest.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> *"A $0/month context-aware, multimodal second brain, double-entry financial operating system, and four-mind autonomous executive organization powered by Google Gemini, Chief of Staff Council, SQLite, WhatsApp Cloud API, Telegram Bot, and Notion."*

---

## ⚡ What is Ocean?

**Ocean is not a task manager, a productivity app, or a simple chatbot.**

It is your **Personal Executive Organization**—operating as an integrated, shared-memory executive staff for an ambitious technical builder optimizing for **long-term leverage, professional reputation, career optionality, and personal autonomy**.

Most personal operating systems fail because they optimize for **task volume** (doing things fast). Ocean optimizes for **Decision Quality** (doing the right things). It views your life through capital allocation, asset portfolios, red-team pre-mortems, and mathematical invariants rather than endless to-do lists.

You communicate with Ocean directly via **WhatsApp** and **Telegram** in natural human language: drop links, snap receipts and whiteboard diagrams, review LeetCode algorithms automatically from GitHub pushes, manage finances through a strict double-entry accounting engine, govern long-term graph memory, undo accidental mutations with 0ms latency, and convene an **Executive Council** for high-stakes strategic decision making.

---

## 🏛️ The Four-Tier Executive Hierarchy

Ocean unifies constitution, portfolio strategy, multi-mind executive intelligence, and tactical execution across four distinct tiers:

```mermaid
graph TD
    subgraph Tier 1: Strategic Constitution ["Tier 1: Strategic Constitution (Immutable Bedrock)"]
        CONST["Optimization Function · Decision Hierarchy · Core Identity · Invariants"]
    end

    subgraph Tier 2: Strategic Portfolio ["Tier 2: Strategic Portfolio & Capital Model"]
        PORT["Asset Allocation: Ocean · UMass/Research · Career · Health · Network"]
        CAP["7-Dimensional Capital Accounting: Technical · Social · Reputational · Financial · Health"]
    end

    subgraph Tier 3: Executive Staff ["Tier 3: Executive Intelligence (Chief of Staff)"]
        COS["Chief of Staff Orchestrator"]
        IA["1. Investment Advisor<br/>(Capital Allocation & Opportunity Cost)"]
        EC["2. Executive Coach<br/>(Accountability & 6 Weekly Questions)"]
        OM["3. Operations Manager<br/>(Scheduling, Tasks & Feasibility)"]
        DA["4. Devil's Advocate<br/>(Red-Teaming, Pre-Mortems & Fragility)"]
    end

    subgraph Tier 4: Execution Engines ["Tier 4: Unified Execution Engines"]
        OPS["Operations Engine (Tasks / Hierarchy / 0ms Rollbacks)"]
        FIN["Finances 2.0 Engine (Double-Entry / Discrete Forecasting)"]
        LRN["Learning Engine (LeetCode / Grounded Curriculum)"]
        KNW["Knowledge Engine (Graph DB / Memory Governance)"]
    end

    CONST -->|Governs & Constrains| PORT
    PORT -->|Directs & Weights| COS
    COS --> IA & EC & OM & DA
    IA & EC & OM & DA -->|Deliberates & Synthesizes| COS
    COS -->|Dispatches Directives| Tier 4
    Tier 4 -->|Logs Capital Transactions & Evidence| CAP
```

---

## 🌟 System Architecture & Ingress Dispatch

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
 │ REST API (/motion/*)      │──┘      │      │  🏛️ Executive  ││ 💰 Finance ││  🌊 Ocean Core │      │
 └───────────────────────────┘         │      │  (Staff/Motion)││ (Ledger OS)││  (Execution)   │      │
                                       │      └───────┬───────┘└──────┬─────┘└────────┬───────┘      │
                                       │              │               │               │              │
                                       │  ┌───────────┴───────────────┴───────────────┴───────────┐  │
                                       │  │ • Chief of Staff Council   • SQLite Single Record DB  │  │
                                       │  │ • 7-Capital Vector Ledger  • 3-Tier Matcher & Rollback│  │
                                       │  │ • Immutable Constitution   • Async Background Pipeline│  │
                                       │  └───────────────────────────┬───────────────────────────┘  │
                                       └──────────────────────────────┼──────────────────────────────┘
                                                                      │
                                       ┌──────────────────────────────┴──────────────────────────────┐
                                       ▼                                                             ▼
                        ┌──────────────────────────────┐                            ┌────────────────────────────────┐
                        │       Notion Workspace       │                            │  Proactive Outbound Broadcast  │
                        │ • Tasks Tracker DB           │                            │ • WhatsApp 24h Template Alerts │
                        │ • Dynamic Hierarchy Folders  │                            │ • Telegram Scheduled Digests   │
                        │ • Subjects & Resources DB    │                            │ • Executive Sunday Briefings   │
                        │ • Substack & Ramblings DB    │                            │ • Cash Flow & Runway Alerts    │
                        │ • Transactions & Budgets DB  │                            │ • Morning Actionable Deadlines │
                        │ • LeetCode Log DB            │                            │ • Autonomous Rebalancing Alerts│
                        └──────────────────────────────┘                            └────────────────────────────────┘
```

---

## 💎 Core Subsystems & Superpowers

### 🏛️ Part 1: The Personal Executive Staff & Strategic Intelligence

Rather than a single prompt trying to do everything, Ocean deploys a **Four-Mind Executive Staff** orchestrated by the **Chief of Staff**:

```
                                 [ User Proposal / Strategic Dilemma ]
                                                  │
                                                  ▼
                                     Chief of Staff Orchestrator
                                                  │
                ┌───────────────────┬─────────────┴─────┬───────────────────┐
                ▼                   ▼                   ▼                   ▼
      [ Investment Advisor ] [ Executive Coach ] [ Operations Mgr ] [ Devil's Advocate ]
      - Capital Return       - Socratic Query    - Feasibility      - Failure Modes
      - Opportunity Cost     - Accountability    - Schedule/Block   - Blind Spots
      - Asymmetric Upside    - 6 Reflection Qs   - Mechanics        - Pre-Mortem (6mo)
                │                   │                   │                   │
                └───────────────────┴─────────────┬─────┴───────────────────┘
                                                  ▼
                                    Chief of Staff Council Synthesis
                                    - Unified Strategic Verdict
                                    - Multi-Capital Return Matrix
                                    - Actionable Executive Directives
```

* **The Four Executive Minds (`app/executive/`)**:
  1. **Investment Advisor (`investment_advisor.py`)**: Treats time, energy, and attention as scarce capital. Computes expected returns across the 7 capital dimensions, detects asymmetric upside, and highlights explicit opportunity costs (*"Spending 15h here delays Ocean milestone delivery by 2 weeks"*).
  2. **Executive Coach (`coach.py`)**: Dedicated Socratic challenger. Diagnoses underlying intent, prevents vanity traps, protects against cognitive burnout, and evaluates the **6 Core Reflection Questions** during weekly reviews.
  3. **Operations Manager (`operations_manager.py`)**: Pragmatic execution architect. Evaluates calendar feasibility, computes focus block requirements, and decomposes strategic directives into Notion sprints.
  4. **Devil's Advocate (`devils_advocate.py`)**: Dedicated internal red team. Forces examination of disconfirming evidence, uncovers hidden fragility, and generates ruthless **6-month pre-mortem failure mode simulations** (*"Here's why this could be a terrible decision"*).
* **Tier 1: Strategic Constitution (`app/core/constitution.py`)**: Stores enduring invariants only (Mission, 4 Pillars of Success, Decision Hierarchy, Market Value Principle, Guardrails). Strictly read-only for autonomous routines; changes require an explicit human ratification ceremony (`ratify_amendment`) with append-only audit logging.
* **Tier 2: 7-Dimensional Capital Accounting Model (`app/core/capital.py`)**: Quantifies multi-capital state transitions:
  $$\Delta \mathbf{C} = [\Delta\text{Technical}, \Delta\text{Financial}, \Delta\text{Social}, \Delta\text{Reputational}, \Delta\text{Knowledge}, \Delta\text{Execution}, \Delta\text{Health}]$$
  Every logged activity and decision is treated as an investment transaction that modifies capital reserves and tracks 7-day velocity vectors.
* **Tier 2: Strategic Portfolio Holdings (`app/core/portfolio.py`)**: Replaces linear trajectories with Berkshire-style portfolio positions (`Ocean`, `UMass MS`, `Career`, `Health`, `Network`) tracking target vs. actual % allocations, momentum, downside risks, and allocation drift alerts.
* **Cognitive Energy & Fatigue Monitor (`app/motion/energy_monitor.py`)**: Monitors activity dynamics, consecutive high-intensity days, and session distributions to calculate `FatigueRiskScore` (0–100%), `FlowVsThrashRatio`, and `BurnoutRiskLevel` (`LOW`, `ELEVATED`, `HIGH`, `CRITICAL`) to recommend timely decompression buffers.
* **Initiative Milestones & Critical Path Engine (`app/motion/milestones.py`)**: Constructs dependency Directed Acyclic Graphs (DAGs) across initiatives, computes the critical path determining completion timelines, and alerts on bottleneck milestones with negative velocity variance.
* **Autonomous Executive Briefing Generator (`app/motion/executive_briefing.py`)**: Synthesizes alignment indices, velocity gauges, critical path statuses, top strategic bottlenecks, and one-click trajectory calibrations into an executive Sunday briefing.

---

### 💰 Part 2: Finances 2.0 — Pure Double-Entry Personal Finance OS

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
* **Discrete Event-Driven Cash Flow Simulation (`app/finance/forecast_service.py`)**: Replays recurring subscriptions, graduate stipends on the 1st/15th, credit card statement due dates, and 60-day baseline variable burn. Calculates exact runway days until $0.00 and flags low cash crunch points.
* **Simplified Roommate Debt Engine (`app/finance/debt_engine.py`)**: Computes multi-party net balances ($N_i = \text{Paid} - \text{Owed}$) and executes a Splitwise-style greedy debtor-creditor matching algorithm that mathematically minimizes the number of settlement transactions.
* **Merchant Normalization & Temporal Habit Memory (`app/finance/merchant_service.py`)**: Normalizes messy payment processor strings (`SQ *`, `TST *`, `AMZN MKTPLACE`) with persistent category memory governed by exponential confidence decay ($e^{-\lambda \cdot \Delta t}$).
* **Perceptual Image Hashing & Safe Human-in-the-Loop (`app/finance/receipt_service.py`)**: 64-bit difference hashing (dHash) prevents duplicate receipt logging across image compressions, paired with multi-signal confirmation guardrails for high outlays ($> \$150$), low OCR confidence ($< 85\%$), or arithmetic discrepancies.
* **Dedicated Financial Query Layer (`app/finance/query_service.py`)**: Answers natural language and structured financial questions (*"How much did I spend at Costco this year?"*, *"Show expenses above $100"*, *"Explain my runway"*).

---

### 🌊 Part 3: Ocean Core — Execution, Workflows & Knowledge Management

```
                               ┌───────────────────────────┐
                               │     🌊 Ocean Core v4.0    │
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
* **3-Tier Entity Resolution & Disambiguation Menus (`app/matcher.py`)**: RapidFuzz lexical matching $\rightarrow$ SentenceTransformer MiniLM semantic embeddings $\rightarrow$ interactive numbered disambiguation menus (1, 2, 3) with stateful conversational memory.
* **Persistent Knowledge Graph & Memory Governance (`app/graph_memory_service.py`)**: SQLite-backed entity-relation graph (`data/ocean_graph.db`) with node lifecycle management (`ACTIVE`, `SUPERSEDED`, `COMPLETED`, `DEPRECATED`), conversational memory commands (*"forget"*, *"update memory"*, *"inspect memory"*), and automatic Notion graph sync.
* **Intelligent LeetCode Engine with NeetCode 150/250 (`app/leetcode_service.py`)**: Automatically reviews solutions from GitHub LeetHub webhook pushes (`POST /webhook/github`), queries the LeetCode GraphQL API, classifies into NeetCode 150/250 tracks across 18 algorithmic categories, generates $O(N)$ complexity breakdowns and edge-case interview challenges, and manages spaced repetition.
* **Curriculum Compiler & Grounding Engine (`app/learning_service.py`)**: Generates structured study plans with embedded clickable paper, documentation, and video links, synchronizing `Subjects`, `Resources`, and `Tasks Tracker` with a visual `% Completed` progress bar.
* **1-Tap URL "Drop & Digest" (`app/url_digest_service.py`)**: Send any link (ArXiv paper, GitHub repo, Substack article, blog post, or YouTube video) with zero prompt to extract core essence, practical implications, and auto-log to Notion with domain tags.
* **Multimodal Vision & Whiteboard Capture (`app/media_service.py`)**: Ingests photos of whiteboard architecture diagrams, handwritten notes, code screenshots, receipts, or official documents directly in WhatsApp and Telegram.
* **Proactive WhatsApp & Telegram Outbound Engine (`app/notifier.py`, `app/whatsapp_client.py`)**: Dispatches outbound task reminders and velocity digests. Outside Meta's 24-hour service window, Ocean automatically falls back to an approved `ocean_notification` **Utility Template** for $0.

---

## 📁 Repository Architecture

```
notion-assistant/
├── app/
│   ├── main.py                   # FastAPI application entrypoint & webhook router
│   ├── dispatcher.py             # Unified message & module action dispatcher
│   ├── parsers.py                # 2-stage Gemini intent classifier & schema parsers
│   ├── schemas.py                # Pydantic schemas for structured validation
│   ├── module_handlers.py        # Polymorphic module execution handlers
│   ├── core/                     # 🏛️ Core Platform Primitives & Invariants
│   │   ├── __init__.py           # Core exports
│   │   ├── constitution.py       # Tier 1 Strategic Constitution & Ratification Engine
│   │   ├── capital.py            # 7-Dimensional Multi-Capital Accounting & Ledger Engine
│   │   ├── portfolio.py          # Tier 2 Strategic Portfolio Engine & Allocation Drift
│   │   ├── event_bus.py          # Asynchronous Event Bus & Subscription Runtime
│   │   ├── state_store.py        # Thread-safe SQLite Persistent State Store
│   │   ├── pipeline.py           # Invariant validation pipelines
│   │   └── logging.py            # Structured JSON logger & context propagation
│   ├── executive/                # 👔 Four-Mind Executive Staff Suite
│   │   ├── __init__.py           # Executive Staff exports
│   │   ├── chief_of_staff.py     # Chief of Staff Orchestrator & Deliberation Engine
│   │   ├── investment_advisor.py # Capital Allocation & Opportunity Cost Analyzer
│   │   ├── coach.py              # Socratic Inquiry, Accountability & 6 Reflection Qs
│   │   ├── operations_manager.py # Execution Mechanics, Sprints & Focus Block Scheduling
│   │   ├── devils_advocate.py    # Dedicated Red Team Pre-Mortem Failure Analyzer
│   │   └── council.py            # Executive Council Deliberation Model & Formatter
│   ├── finance/                  # 💰 Finances 2.0 Double-Entry Core Subsystem
│   │   ├── __init__.py           # Package exports & public API
│   │   ├── models.py             # Double-entry, posting, forecast & advisory schemas
│   │   ├── ledger.py             # SQLite double-entry engine, dynamic views & migration runner
│   │   ├── merchant_service.py   # Merchant normalizer & alias memory with decay
│   │   ├── credit_service.py     # Credit card lifecycle & utilization alerts
│   │   ├── budget_service.py     # Category envelope budgeting & daily burn pacing
│   │   ├── forecast_service.py   # Discrete event timeline simulator & runway forecaster
│   │   ├── debt_engine.py        # Splitwise-style greedy roommate settlement engine
│   │   ├── receipt_service.py    # 64-bit dHash perceptual hashing & confirmation heuristics
│   │   ├── query_service.py      # Dedicated natural language financial query engine
│   │   └── advisory_service.py   # Explainable prioritized proactive financial advisor
│   ├── motion/                   # 🧭 Strategic Mentorship & Ingress Subsystem
│   │   ├── __init__.py           # Subsystem initialization & package exports
│   │   ├── router.py             # Persona router (@motion vs @council vs execution)
│   │   ├── api.py                # Strategic REST API router (/motion/*)
│   │   ├── spec.py               # Core persona specifications & invariants
│   │   ├── schemas.py            # Motion Pydantic data models & state structures
│   │   ├── storage.py            # Atomic JSON persistence & transaction manager
│   │   ├── strategic_model.py    # Strategic Model service (Identity, Portfolio, Initiatives)
│   │   ├── ingestion.py          # Automated background evidence ingestion engine
│   │   ├── synthesis.py          # Multi-window observation & hypothesis engine
│   │   ├── drift_detector.py     # Strategic drift & alignment index detector
│   │   ├── forecaster.py         # Predictive trajectory forecaster & scenario simulator
│   │   ├── energy_monitor.py     # Cognitive energy, fatigue & sustainability monitor
│   │   ├── milestones.py         # Initiative milestones & critical path DAG engine
│   │   ├── socratic.py           # Socratic mentorship & pre-mortem dialogue
│   │   ├── executive_briefing.py # Autonomous executive Sunday briefing generator
│   │   ├── attribution.py        # Multi-hop causal attribution engine ("Why do I believe this?")
│   │   ├── accountability.py     # Decision journal & human override monitor
│   │   ├── mentorship_service.py # Strategic consultation coordinator
│   │   ├── retrieval.py          # Semantic strategic context retriever
│   │   └── permissions.py        # Tool permission enforcer (read-only strategy)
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
│   ├── weekly_digest_service.py  # Weekly velocity review pipeline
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
│   └── config.py                 # Fail-fast environment configuration
├── cron/
│   ├── check_reminders.py        # Morning deadline check & task digest
│   ├── cleanup_leetcode.py       # Spaced repetition practice status cleaner
│   ├── find_duplicates.py        # Hybrid fuzzy duplicate audit & cleanup reporter
│   └── weekly_digest.py          # Automated Sunday velocity digest runner
├── docs/
│   ├── ocean_motion_spec.md      # Ocean Motion foundation specification
│   ├── motion_v2_spec.md         # Motion v2 automated evidence & drift specification
│   └── motion_v3_spec.md         # Motion v3 predictive trajectory & Socratic spec
├── tests/                        # Comprehensive test suite (344 unit, integration & invariant tests)
│   ├── test_constitution.py      # Tier 1 Constitution immutable invariant tests
│   ├── test_capital.py           # 7-Dimensional Capital Accounting ledger tests
│   ├── test_portfolio.py         # Strategic Portfolio & Allocation Drift tests
│   ├── test_executive_staff.py   # Chief of Staff Council & 4 Minds tests
│   ├── test_finance_v2.py        # Double-entry accounting & forecasting tests
│   └── test_motion.py            # Motion strategic mentorship integration tests
├── requirements.txt              # Production Python dependencies
├── pyproject.toml                # Build system & pytest configuration
└── Procfile                      # Web process definition
```

---

## 💬 Conversational Syntax & Examples

### 1. Executive Staff Council & Strategic Operations
* `"council Should I join Professor X's Distributed Systems Lab for a semester project?"` $\rightarrow$ Convenes Chief of Staff, Investment Advisor (capital ROI), Devil's Advocate (pre-mortem failure modes), Coach (intent), and Operations Manager (focus blocks).
* `"constitution"` $\rightarrow$ Inspects Tier 1 immutable Strategic Constitution, 4 Pillars of Success, and Decision Hierarchy.
* `"portfolio"` $\rightarrow$ Displays Strategic Portfolio holdings, target vs. actual % allocations, and risk profiles.
* `"capital"` $\rightarrow$ Shows current 7-Dimensional Capital Reserves and 7-day velocity vector ($\Delta\text{Technical}$, $\Delta\text{Social}$, etc.).
* `"pre-mortem MSCS Thesis"` $\rightarrow$ Runs prospective hindsight failure simulations (*"Imagine it is 6 months from now and this failed. What went wrong?"*).
* `"briefing"` $\rightarrow$ Generates autonomous Sunday Executive Briefing evaluating the 6 Core Constitutional Questions.

### 2. Finances 2.0 (Double-Entry Core & Proactive Advisory)
* `"spent $45 at Stop & Shop on groceries using Chase"` $\rightarrow$ Posts balanced double-entry transaction.
* `"dinner was $90 with Rehan and Alex, I paid with Discover"` $\rightarrow$ Automatically splits 3-ways, debts Alex and Rehan, and records payment.
* `"Rehan paid me back $30"` $\rightarrow$ Clears roommate receivable and credits Checking.
* `"transferred $500 from Chase to Forex card"` $\rightarrow$ Internal transfer preserving Net Worth.
* `"How much did I spend at Costco this year?"` $\rightarrow$ Dedicated merchant analytics.
* `"Show all expenses above $100"` $\rightarrow$ Threshold expense filter.
* `"Why is my runway shorter?"` / `"Explain my runway"` $\rightarrow$ Step-by-step cash flow trajectory explanation.
* Snap a receipt photo $\rightarrow$ OCR extraction, 64-bit dHash deduplication, and automated posting.

### 3. Fast-Paths & Tasks
* `"today"` $\rightarrow$ Instant listing of today's tasks (0ms LLM latency).
* `"Add high priority task: Submit CICS scholarship app due Friday #Schoolwork"`
* `"What are my high priority tasks?"` followed by `"others?"` $\rightarrow$ Paginated pending tasks.
* `"Mark Berkshire Dining done"` $\rightarrow$ Completes task and returns direct Notion URL.
* `"Postpone all UMass tasks by 3 days"` $\rightarrow$ Batch due date adjustment.

### 4. Autonomous Rollback & Compound Corrections
* `"undo"` / `"revert"` / `"cancel last action"` $\rightarrow$ Instantly reverts last mutation (0ms LLM latency).
* `"no, delete those two tasks and put it in reading list"` $\rightarrow$ Deletes created tasks and reroutes items to Reading List in a single atomic transaction.
* `"archive all Read & Annotate tasks, set X to high priority, and move these books to reading list"` $\rightarrow$ Multi-step compound execution.

### 5. Dynamic Folder Explorer & Block QA
* `"What's in my notes folder?"` $\rightarrow$ Lists child pages with breadcrumb paths and URLs.
* `"What's in that year one budget?"` $\rightarrow$ Deeply extracts block contents and synthesizes exact line items.
* `"Send finances to archive"` $\rightarrow$ Non-destructive archival guidance.

### 6. Memory Governance & Knowledge Graph
* `"Forget grad school application notes"` $\rightarrow$ Soft-deletes matching knowledge graph entities.
* `"Update memory: I started my MSCS at UMass"` $\rightarrow$ Supersedes outdated nodes and creates active records.
* `"What do you remember about UMass?"` $\rightarrow$ Displays active entities and relationships.

### 7. Learning, Research & URLs
* `"Build study plan for Mixture of Experts architecture"` $\rightarrow$ Compiles complete syllabus with clickable papers and synchronizes Notion databases.
* Send `https://arxiv.org/abs/2401.xxxxx` $\rightarrow$ Instant "Drop & Digest" summary and domain tagging.

### 8. LeetCode & Code Review
* Push solution via LeetHub $\rightarrow$ Automatic review, NeetCode classification, complexity analysis, and spaced repetition scheduling.
* `"Review LeetCode #206 Reverse Linked List"` $\rightarrow$ On-demand review and challenge question generation.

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
# Run all unit, integration, invariant, and executive staff tests (344 tests)
pytest -v
```

---

## 🧪 Maintenance & Cron Scripts

Trigger any maintenance pipeline locally:

```bash
# Run Sunday evening Executive Velocity digest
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
| **Accounting, Graph & Executive State** | Local SQLite & JSON Stores | Embedded on-disk ACID databases | **$0.00** |
| **Proactive Cron Jobs** | GitHub Actions | 2,000 free workflow minutes/month | **$0.00** |
| **Total** | | | **$0.00 / month** |

---

## 📜 License
Distributed under the **MIT License**. See `LICENSE` for more details.

---

<p align="center">
  <b>Ocean</b> — Crafted with ❤️ by <a href="https://github.com/RohanMali2003">Rohan Mali</a> & powered by Google Gemini.
</p>
