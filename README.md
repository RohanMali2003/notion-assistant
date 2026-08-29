# Ocean — Personal Automation & Second-Brain System

**Ocean** is a personal automation system that combines task management, financial accounting, knowledge management, and structured decision support into a single conversational interface. It runs on WhatsApp and Telegram, uses Notion as the primary user-facing database, and stores high-integrity computed state (finances, knowledge graph, strategic model) locally in SQLite.

Rather than optimizing purely for task throughput, several of Ocean's subsystems are built around **decision quality**: a double-entry accounting engine for finances, a lightweight capital-allocation model for time and effort, and a set of structured prompts (pre-mortems, portfolio reviews) intended to support higher-stakes decisions rather than just track to-dos.

You interact with Ocean in natural language over **WhatsApp** and **Telegram**: send text for quick tasks and queries, send photos of receipts or whiteboards for Gemini Vision to process, push code to trigger automatic LeetCode review via a GitHub webhook, and query finances, tasks, or notes conversationally. Fast-path commands (e.g. `"today"`, `"undo"`) bypass the LLM entirely for 0ms-latency responses.

---

## Architecture

Ocean is organized into four tiers: an immutable strategic constitution, a strategic portfolio/capital model, an executive intelligence layer (Chief of Staff and four advisory "minds"), and the execution engines that actually read and write data.

```mermaid
graph TD
    subgraph Tier1["Tier 1: Strategic Constitution (Immutable Bedrock)"]
        CONST["Optimization Function · Decision Hierarchy · Core Identity · Invariants"]
    end

    subgraph Tier2["Tier 2: Strategic Portfolio & Capital Model"]
        PORT["Asset Allocation: Ocean · UMass/Research · Career · Health · Network"]
        CAP["7-Dimensional Capital Accounting: Technical · Social · Reputational · Financial · Health"]
    end

    subgraph Tier3["Tier 3: Executive Intelligence (Chief of Staff)"]
        COS["Chief of Staff Orchestrator"]
        IA["1. Investment Advisor<br/>(Capital Allocation & Opportunity Cost)"]
        EC["2. Executive Coach<br/>(Accountability & 6 Weekly Questions)"]
        OM["3. Operations Manager<br/>(Scheduling, Tasks & Feasibility)"]
        DA["4. Devil's Advocate<br/>(Red-Teaming, Pre-Mortems & Fragility)"]
    end

    subgraph Tier4["Tier 4: Execution Engines"]
        OPS["Operations Engine (Tasks / Hierarchy / 0ms Rollbacks)"]
        FIN["Finances 2.0 Engine (Double-Entry / Discrete Forecasting)"]
        LRN["Learning Engine (LeetCode / Grounded Curriculum)"]
        KNW["Knowledge Engine (Graph DB / Memory Governance)"]
    end

    CONST -->|Governs & Constrains| PORT
    PORT -->|Directs & Weights| COS
    COS --> IA & EC & OM & DA
    IA & EC & OM & DA -->|Deliberates & Synthesizes| COS
    COS -->|Dispatches Directives| Tier4
    Tier4 -->|Logs Capital Transactions & Evidence| CAP
```

---

## Ingress and Dispatch

```
┌───────────────────────────┐ ┌─────────────────────────────────────────────────────────────┐
│ WhatsApp (Meta Cloud API) │──┐ │                   FastAPI Webhook Server                    │
└───────────────────────────┘  │ │                  (Hosted 24/7 on Render)                  │
┌───────────────────────────┐  │ │                                                           │
│     Telegram Bot API      │──┼─┼─▶ ┌─────────────────────────────────────────────────────┐ │
└───────────────────────────┘  │ │   │                   Persona Router                    │ │
┌───────────────────────────┐  │ │   └───────────┬──────────────┬──────────────┬───────────┘ │
│   GitHub Push (LeetHub)   │──┤ │               │              │              │             │
└───────────────────────────┘  │ │               ▼              ▼              ▼             │
┌───────────────────────────┐  │ │        ┌───────────────┐┌────────────┐┌────────────────┐  │
│   REST API (/motion/*)    │──┘ │        │   Executive   ││  Finance   ││   Ocean Core   │  │
└───────────────────────────┘    │        │ (Staff/Motion)││(Ledger OS) ││  (Execution)   │  │
                                 │        └───────┬───────┘└──────┬─────┘└────────┬───────┘  │
                                 │                │               │               │          │
                                 │   ┌────────────┴───────────────┴───────────────┴──────┐   │
                                 │   │ • Chief of Staff Council • SQLite Single Record DB│   │
                                 │   │ • 7-Capital Vector Ledger• 3-Tier Matcher & Undo  │   │
                                 │   │ • Immutable Constitution • Async Background Tasks │   │
                                 │   └───────────────────────────┬───────────────────────┘   │
                                 └───────────────────────────────┼───────────────────────────┘
                                                                 │
                                 ┌───────────────────────────────┴───────────────────────────┐
                                 ▼                                                           ▼
                  ┌──────────────────────────────┐            ┌────────────────────────────────┐
                  │       Notion Workspace       │            │  Proactive Outbound Broadcast  │
                  │ • Tasks Tracker DB           │            │ • WhatsApp 24h Template Alerts │
                  │ • Dynamic Hierarchy Folders  │            │ • Telegram Scheduled Digests   │
                  │ • Subjects & Resources DB    │            │ • Executive Sunday Briefings   │
                  │ • Substack & Ramblings DB    │            │ • Cash Flow & Runway Alerts    │
                  │ • Transactions & Budgets DB  │            │ • Morning Actionable Deadlines │
                  │ • LeetCode Log DB            │            │ • Autonomous Rebalancing Alerts│
                  └──────────────────────────────┘            └────────────────────────────────┘
```

---

## Core Subsystems

### 1. Executive Staff & Strategic Intelligence

Rather than a single prompt handling every decision, Ocean routes high-stakes questions through a small set of specialized advisory roles, coordinated by a Chief of Staff orchestrator:

```
                  [ User Proposal / Strategic Dilemma ]
                                    │
                                    ▼
                      Chief of Staff Orchestrator
                                    │
         ┌───────────────────┬──────┴──────┬───────────────────┐
         ▼                   ▼             ▼                   ▼
[ Investment Advisor ] [ Executive Coach ] [ Operations Mgr ] [ Devil's Advocate ]
- Capital Return       - Socratic Query    - Feasibility      - Failure Modes
- Opportunity Cost     - Accountability    - Schedule/Block   - Blind Spots
- Asymmetric Upside    - 6 Reflection Qs   - Mechanics        - Pre-Mortem (6mo)
         │                   │             │                   │
         └───────────────────┴──────┬──────┴───────────────────┘
                                    ▼
                      Chief of Staff Council Synthesis
                      - Unified Strategic Verdict
                      - Multi-Capital Return Matrix
                      - Actionable Executive Directives
```

#### Advisory Roles (`app/executive/`)
* **Investment Advisor (`investment_advisor.py`)** — treats time, energy, and attention as scarce capital. Computes expected returns across the capital dimensions below, and surfaces explicit opportunity costs (e.g. *"spending 15h here delays the Ocean milestone by 2 weeks"*).
* **Executive Coach (`coach.py`)** — a Socratic questioner intended to surface underlying intent, flag potential burnout, and run through a fixed set of reflection questions during weekly reviews.
* **Operations Manager (`operations_manager.py`)** — checks calendar feasibility, estimates focus-block requirements, and decomposes directives into Notion sprints.
* **Devil's Advocate (`devils_advocate.py`)** — a dedicated red-team role that argues against the proposal and runs a 6-month pre-mortem (*"here's why this could fail"*).

#### Supporting Components
* **Strategic Constitution (`app/core/constitution.py`)** — stores a small set of durable invariants (mission, decision hierarchy, guardrails). Read-only for autonomous routines; changes require an explicit human ratification step (`ratify_amendment`) with append-only audit logging.
* **7-Dimensional Capital Accounting (`app/core/capital.py`)** — tracks a vector of capital state across Technical, Financial, Social, Reputational, Knowledge, Execution, and Health dimensions, updated as logged activities are treated as capital transactions:
  $$\Delta \mathbf{C} = [\Delta\text{Technical}, \Delta\text{Financial}, \Delta\text{Social}, \Delta\text{Reputational}, \Delta\text{Knowledge}, \Delta\text{Execution}, \Delta\text{Health}]$$
* **Strategic Portfolio (`app/core/portfolio.py`)** — tracks target vs. actual allocation across a small set of "holdings" (Ocean, coursework, career, health, network), along with momentum and drift alerts.
* **Cognitive Energy & Fatigue Monitor (`app/motion/energy_monitor.py`)** — estimates a `FatigueRiskScore` (0–100), `FlowVsThrashRatio`, and `BurnoutRiskLevel` from activity patterns (consecutive high-intensity days, session distribution) and suggests recovery buffers.
* **Milestone & Critical Path Engine (`app/motion/milestones.py`)** — builds dependency DAGs across initiatives, computes the critical path, and flags milestones with negative velocity variance.
* **Executive Briefing Generator (`app/motion/executive_briefing.py`)** — compiles alignment indices, velocity, critical-path status, and top bottlenecks into a weekly summary.

---

### 2. Finances 2.0 — Double-Entry Personal Finance Engine

```
                             ┌───────────────────────────┐
                             │       Finances 2.0        │
                             └─────────────┬─────────────┘
                                           │
       ┌───────────────────┬───────────────┼───────────────┬───────────────────┐
       ▼                   ▼               ▼               ▼                   ▼
DOUBLE-ENTRY CORE  DISCRETE FORECAST  DEBT SIMPLIFIER  QUERY & ADVISOR  RECEIPT VISION
• Zero stored balances • Day-by-day replay • Greedy net matching • NL query engine  • 64-bit dHash
• v_account_balances • Fixed commitments • Splitwise algorithm • Anomaly detection • Multi-signal guard
• Strict Dr == Cr    • 60d variable burn • Minimized transfers • Habit memory decay• Auto deduplication
• Net worth invariant• Runway days to $0 • Circular clearing  • Severity ranking  • Safe human-in-loop
```

* **Double-entry ledger (`app/finance/ledger.py`)** — authoritative SQLite database (`data/ocean_finances.db`) with no stored account balances. All balances are computed on demand from the `v_account_balances` view ($\sum \text{debits} - \sum \text{credits}$). Enforces strict debit/credit parity, atomic transactions, idempotency keys, and audit-logged void reversals.
* **Cash flow forecasting (`app/finance/forecast_service.py`)** — a discrete, day-by-day event simulation that replays recurring subscriptions, stipend dates, credit card due dates, and a baseline daily burn rate to calculate exact runway days to $0.
* **Roommate debt simplification (`app/finance/debt_engine.py`)** — computes net balances per person and runs a greedy debtor-creditor matching algorithm (Splitwise-style) to minimize the number of settlement transfers.
* **Merchant normalization (`app/finance/merchant_service.py`)** — normalizes noisy payment-processor strings (e.g. `SQ *`, `TST *`, `AMZN MKTPLACE`) and maintains a category mapping with exponential confidence decay over time.
* **Receipt vision (`app/finance/receipt_service.py`)** — perceptual image hashing (64-bit dHash) to prevent duplicate receipt logging, plus confirmation guardrails for large amounts, low OCR confidence, or line items that don't sum to the total.
* **Query layer (`app/finance/query_service.py`)** — answers natural-language and structured financial questions (*"how much did I spend at Costco this year?"*, *"explain my runway"*).

---

### 3. Ocean Core — Execution, Workflows & Knowledge Management

```
                             ┌───────────────────────────┐
                             │        Ocean Core         │
                             └─────────────┬─────────────┘
                                           │
       ┌───────────────────┬───────────────┼───────────────┬───────────────────┐
       ▼                   ▼               ▼               ▼                   ▼
WORKSPACE EXPLORER  ROLLBACK & UNDO  KNOWLEDGE GRAPH  LEETCODE ENGINE  GROUNDED STUDY
• Hierarchy tree graph • Instant undo/revert• SQLite entity DB  • LeetHub GitHub hook• Clickable syllabus
• Deep block QA      • Compound reroute  • Lifecycle states   • NeetCode 150/250   • 3-way DB sync
• Breadcrumbs & search• Mutation audit log• forget / update    • Spaced repetition  • ArXiv / doc citation
```

* **Workspace explorer (`app/workspace_service.py`)** — crawls and caches the Notion workspace tree without hardcoded page IDs, resolves breadcrumb paths, and lists container folders on request.
* **Deep block QA (`app/workspace_service.py`)** — recursively extracts child blocks (paragraphs, lists, tables, to-dos) from a Notion document to answer specific questions grounded in the document's actual content.
* **Rollback & transaction recovery (`app/rollback_service.py`)** — tracks mutations and supports instant undo (`"undo"`, `"revert"`) as well as compound corrections (*"no, delete those two and put it in reading list instead"*).
* **3-tier entity resolution (`app/matcher.py`)** — RapidFuzz lexical matching, then MiniLM semantic embeddings, then an interactive numbered disambiguation menu when neither is confident.
* **Knowledge graph (`app/graph_memory_service.py`)** — a SQLite-backed entity-relation graph (`data/ocean_graph.db`) with node lifecycle states (active, superseded, completed, deprecated) and commands like `"forget"` and `"update memory"`.
* **LeetCode engine (`app/leetcode_service.py`)** — reviews solutions pushed via a LeetHub GitHub webhook, pulls problem metadata from the LeetCode GraphQL API, classifies against the NeetCode 150/250 lists, and generates complexity analysis and follow-up questions.
* **Curriculum compiler (`app/learning_service.py`)** — generates study plans with verified links (dead links filtered via liveness checks) and syncs them into Notion's Subjects/Resources databases.
* **URL digest (`app/url_digest_service.py`)** — summarizes a shared link (paper, repo, article, video) and logs it to Notion with domain tags.
* **Multimodal vision (`app/media_service.py`)** — processes photos of receipts, whiteboards, handwritten notes, or screenshots via Gemini Vision.
* **Notification engine (`app/notifier.py`, `app/whatsapp_client.py`)** — sends reminders and digests over WhatsApp/Telegram, falling back to an approved WhatsApp utility template outside Meta's 24-hour session window.

---

## Repository Layout

```
notion-assistant/
├── app/
│   ├── main.py                  # FastAPI application entrypoint & webhook router
│   ├── dispatcher.py            # Unified message & module action dispatcher
│   ├── parsers.py               # 2-stage Gemini intent classifier & schema parsers
│   ├── schemas.py               # Pydantic schemas for structured validation
│   ├── module_handlers.py       # Polymorphic module execution handlers
│   ├── core/                    # Core platform primitives & invariants
│   │   ├── __init__.py
│   │   ├── constitution.py      # Tier 1 strategic constitution & ratification engine
│   │   ├── capital.py           # 7-dimensional capital accounting & ledger engine
│   │   ├── portfolio.py         # Tier 2 strategic portfolio engine & allocation drift
│   │   ├── event_bus.py         # Asynchronous event bus & subscription runtime
│   │   ├── state_store.py       # Thread-safe SQLite persistent state store
│   │   ├── pipeline.py          # Invariant validation pipelines
│   │   └── logging.py           # Structured JSON logger & context propagation
│   ├── executive/               # Executive advisory suite
│   │   ├── __init__.py
│   │   ├── chief_of_staff.py    # Chief of Staff orchestrator & deliberation engine
│   │   ├── investment_advisor.py# Capital allocation & opportunity cost analysis
│   │   ├── coach.py             # Socratic inquiry, accountability & reflection questions
│   │   ├── operations_manager.py# Execution mechanics, sprints & focus-block scheduling
│   │   ├── devils_advocate.py   # Red-team pre-mortem failure analysis
│   │   └── council.py           # Executive council deliberation model & formatter
│   ├── finance/                 # Finances 2.0 double-entry subsystem
│   │   ├── __init__.py
│   │   ├── models.py            # Double-entry, posting, forecast & advisory schemas
│   │   ├── ledger.py            # SQLite double-entry engine, dynamic views & migrations
│   │   ├── merchant_service.py  # Merchant normalizer & alias memory with decay
│   │   ├── credit_service.py    # Credit card lifecycle & utilization alerts
│   │   ├── budget_service.py    # Category envelope budgeting & daily burn pacing
│   │   ├── forecast_service.py  # Discrete event timeline simulator & runway forecaster
│   │   ├── debt_engine.py       # Greedy roommate settlement engine
│   │   ├── receipt_service.py   # dHash perceptual hashing & confirmation heuristics
│   │   ├── query_service.py     # Natural language financial query engine
│   │   └── advisory_service.py  # Ranked proactive financial advisory
│   ├── motion/                  # Strategic mentorship & ingress subsystem
│   │   ├── __init__.py
│   │   ├── router.py            # Persona router (@motion vs @council vs execution)
│   │   ├── api.py               # Strategic REST API router (/motion/*)
│   │   ├── spec.py              # Core persona specifications & invariants
│   │   ├── schemas.py           # Motion Pydantic data models & state structures
│   │   ├── storage.py           # Atomic JSON persistence & transaction manager
│   │   ├── strategic_model.py   # Strategic model service (identity, portfolio, initiatives)
│   │   ├── ingestion.py         # Automated background evidence ingestion
│   │   ├── synthesis.py         # Multi-window observation & hypothesis engine
│   │   ├── drift_detector.py    # Strategic drift & alignment index detector
│   │   ├── forecaster.py        # Predictive trajectory forecaster & scenario simulator
│   │   ├── energy_monitor.py    # Cognitive energy, fatigue & sustainability monitor
│   │   ├── milestones.py        # Initiative milestones & critical path DAG engine
│   │   ├── socratic.py          # Socratic mentorship & pre-mortem dialogue
│   │   ├── executive_briefing.py# Weekly executive briefing generator
│   │   ├── attribution.py       # Multi-hop causal attribution engine
│   │   ├── accountability.py    # Decision journal & human override monitor
│   │   ├── mentorship_service.py# Strategic consultation coordinator
│   │   ├── retrieval.py         # Semantic strategic context retriever
│   │   └── permissions.py       # Tool permission enforcer (read-only strategy)
│   ├── workspace_service.py     # Dynamic hierarchy crawler & deep block QA
│   ├── rollback_service.py      # Transaction rollback & correction
│   ├── compound_service.py      # Multi-step compound intent execution engine
│   ├── graph_memory_service.py  # SQLite knowledge graph & memory governance
│   ├── notion_schema_engine.py  # Notion database schema introspection & adapters
│   ├── matcher.py               # 3-tier entity resolution (RapidFuzz + MiniLM)
│   ├── tag_directory.py         # Unified tag metadata & database registry
│   ├── task_action_service.py   # Single & batch task lifecycle manager
│   ├── leetcode_service.py      # LeetCode GraphQL, NeetCode & code review engine
│   ├── neetcode_data.py         # NeetCode 150/250 problem catalog & category mappings
│   ├── learning_service.py      # Grounded curriculum compiler & syllabus generator
│   ├── weekly_digest_service.py # Weekly velocity review pipeline
│   ├── search_service.py        # Second-brain workspace search & retrieval
│   ├── url_digest_service.py    # URL scraper & synthesis engine
│   ├── media_service.py         # Multimodal Gemini Vision photo & receipt pipeline
│   ├── memory.py                # Sliding-window conversational memory buffer
│   ├── notion_client.py         # Resilient Notion API client with exponential backoff
│   ├── notion_utils.py          # Notion block builders & markdown sanitizers
│   ├── whatsapp_client.py       # WhatsApp Cloud API & 24h template client
│   ├── telegram_client.py       # Telegram Bot API client
│   ├── notifier.py              # Dual-channel notification broadcaster
│   ├── ai.py                    # Google Gemini AI client factory & structured output
│   └── config.py                # Fail-fast environment configuration
├── cron/
│   ├── check_reminders.py       # Morning deadline check & task digest
│   ├── cleanup_leetcode.py      # Spaced repetition practice status cleaner
│   ├── find_duplicates.py       # Fuzzy duplicate audit & cleanup reporter
│   └── weekly_digest.py         # Automated Sunday velocity digest runner
├── docs/                        # Complete system architecture, user guides & ADRs
│   ├── 00-introduction/         # Philosophy, principles & glossary
│   ├── 01-product/              # Interaction models & design goals
│   ├── 02-architecture/         # Event flows, execution pipelines & persistence
│   ├── 03-capabilities/         # Capabilities (Executive, CRM, Finances, Memory, Tasks)
│   ├── 04-user_guide/           # Operator cookbook, daily workflows & weekly reviews
│   ├── 05-engineering/          # Data model, testing strategy & deployment
│   ├── 06-adrs/                 # Architecture Decision Records (001-006)
│   └── 07-future/               # Roadmap, open questions & research
├── tests/                       # Test suite (359 unit, integration & invariant tests)
│   ├── test_constitution.py     # Tier 1 constitution invariant tests
│   ├── test_capital.py          # Capital accounting ledger tests
│   ├── test_portfolio.py        # Strategic portfolio & allocation drift tests
│   ├── test_executive_staff.py  # Chief of Staff council & advisory role tests
│   ├── test_finance_service.py  # Double-entry accounting & forecasting tests
│   └── test_motion.py           # Motion strategic mentorship integration tests
├── requirements.txt             # Production Python dependencies
├── pyproject.toml               # Build system & pytest configuration
└── Procfile                     # Web process definition
```

---

## Usage Examples

### Executive Staff & Strategic Operations
* `"council Should I join Professor X's Distributed Systems Lab for a semester project?"` — convenes the Chief of Staff, Investment Advisor (capital ROI), Devil's Advocate (pre-mortem), Coach (intent check), and Operations Manager (scheduling feasibility).
* `"constitution"` — displays the current strategic constitution and decision hierarchy.
* `"portfolio"` — shows portfolio holdings, target vs. actual allocation, and risk notes.
* `"capital"` — shows current capital reserves and 7-day velocity vector.
* `"pre-mortem MSCS Thesis"` — runs a prospective-hindsight failure simulation.
* `"briefing"` — generates the weekly executive briefing.

### Finances 2.0
* `"spent $45 at Stop & Shop on groceries using Chase"` — posts a balanced double-entry transaction.
* `"dinner was $90 with Rehan and Alex, I paid with Discover"` — splits the bill three ways and records the resulting receivables.
* `"Rehan paid me back $30"` — clears the receivable and credits Checking.
* `"transferred $500 from Chase to Forex card"` — records an internal transfer that preserves net worth.
* `"How much did I spend at Costco this year?"` — merchant-level analytics.
* `"Show all expenses above $100"` — threshold expense filter.
* `"Why is my runway shorter?"` — explains the cash flow trajectory.
* *Sending a receipt photo* triggers OCR extraction, duplicate detection, and automatic posting.

### Fast-Paths & Tasks
* `"today"` — instant listing of today's tasks (0ms LLM latency).
* `"Add high priority task: Submit CICS scholarship app due Friday #Schoolwork"`
* `"What are my high priority tasks?"` then `"others?"` — paginated results.
* `"Mark Berkshire Dining done"` — completes the task and returns the Notion URL.
* `"Postpone all UMass tasks by 3 days"` — batch due-date adjustment.

### Rollback & Compound Corrections
* `"undo"` / `"revert"` / `"cancel last action"` — instantly reverts the last mutation.
* `"no, delete those two tasks and put it in reading list"` — deletes the created tasks and reroutes the items in one atomic step.
* `"archive all Read & Annotate tasks, set X to high priority, and move these books to reading list"` — multi-step compound execution.

### Workspace Explorer & Block QA
* `"What's in my notes folder?"` — lists child pages with breadcrumb paths.
* `"What's in that year one budget?"` — extracts block content and answers with specific line items.
* `"Send finances to archive"` — non-destructive archival guidance.

### Memory & Knowledge Graph
* `"Forget grad school application notes"` — soft-deletes matching entities.
* `"Update memory: I started my MSCS at UMass"` — supersedes outdated nodes.
* `"What do you remember about UMass?"` — lists active entities and relationships.

### Learning, Research & URLs
* `"Build study plan for Mixture of Experts architecture"` — compiles a syllabus with verified links and syncs it to Notion.
* *Sending an arXiv link* triggers a summary and automatic tagging.

### LeetCode & Code Review
* Pushing a solution via **LeetHub** triggers automatic review, NeetCode classification, and complexity analysis.
* `"Review LeetCode #206 Reverse Linked List"` — on-demand review and follow-up questions.

---

## Setup

### 1. Clone & Install
```bash
git clone https://github.com/RohanMali2003/notion-assistant.git
cd notion-assistant
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:

```env
# --- Notion credentials & database IDs ---
NOTION_TOKEN=secret_your_notion_integration_token
NOTION_DATABASE_ID=your_tasks_database_id
NOTION_TASKS_DB_ID=your_tasks_database_id
NOTION_SUBJECTS_DB_ID=your_subjects_database_id
NOTION_RESOURCES_DB_ID=your_resources_database_id
NOTION_SUBSTACK_ID=your_substack_database_id
NOTION_RAMBLINGS_ID=your_ramblings_database_id
NOTION_DAILY_LOGS_ID=your_daily_logs_database_id
NOTION_LEETCODE_LOG_DB_ID=your_leetcode_database_id

# --- Google Gemini ---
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

# --- GitHub integration (LeetHub) ---
GITHUB_PAT=your_github_personal_access_token
GITHUB_LEETHUB_REPO=your_username/leetcode-solutions

# --- App settings ---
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

### 4. Run Tests
```bash
pytest -v
```

---

## Maintenance & Cron Scripts

```bash
# Sunday evening velocity digest
python cron/weekly_digest.py

# Morning deadline check & task reminder
python cron/check_reminders.py

# LeetCode spaced-repetition status cleaner
python cron/cleanup_leetcode.py

# Fuzzy duplicate detection audit
python cron/find_duplicates.py

# Validate configured Notion database IDs
python scripts/audit_database_ids.py
```

---

## Infrastructure & Cost

| Component | Provider | Tier | Cost |
| :--- | :--- | :--- | :--- |
| **Messaging (WhatsApp)** | Meta WhatsApp Cloud API | Free tier (1,000 service conversations/mo + utility template fallback) | $0.00 |
| **Messaging (Telegram)** | Telegram Bot API | Unlimited free tier | $0.00 |
| **Compute / API server** | Render Web Service | Free instance tier | $0.00 |
| **Intelligence** | Google AI Studio (Gemini) | Free tier | $0.00 |
| **Database & second brain** | Notion API | Free integration tier | $0.00 |
| **Accounting, graph & executive state** | Local SQLite & JSON stores | Embedded on-disk databases | $0.00 |
| **Proactive cron jobs** | GitHub Actions | 2,000 free workflow minutes/mo | $0.00 |
| **Total** | | | **$0.00 / month** |

---

## License

Distributed under the MIT License. See `LICENSE` for details.

Maintained by [Rohan Mali](https://github.com/RohanMali2003).
