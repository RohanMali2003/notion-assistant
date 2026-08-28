# System Overview

Ocean is architected as a four-tier operating system designed to ensure that low-level tactical execution remains strictly aligned with long-term strategic invariants.

---

## 1. Purpose

Traditional assistant architectures connect natural language prompts directly to database tools. This naive approach creates several fatal architectural flaws:
- **Strategic Drift**: The assistant treats all requests with equal weight, allowing low-value administrative tasks to consume memory and priority.
- **Context Pollution**: Prompts accumulate endless conversation turns, degrading model attention and generating hallucinations.
- **State Fragility**: Single-entry databases and direct API writes lack auditability, transactional recovery, and mathematical invariants.

Ocean solves this with a strictly layered 4-tier architecture, where higher tiers govern and constrain lower tiers, and lower tiers feed structured empirical evidence back up to higher tiers.

---

## 2. The 4-Tier Architecture

```mermaid
graph TD
    subgraph Tier1["Tier 1: Strategic Constitution (Immutable Bedrock)"]
        CONST["Optimization Function · Decision Hierarchy · Core Identity · Invariants"]
    end

    subgraph Tier2["Tier 2: Strategic Portfolio & Capital Model"]
        PORT["Asset Allocation: Ocean · Research · Career · Health · Network"]
        CAP["7-Dimensional Capital Accounting: Technical · Social · Reputational · Financial · Health"]
    end

    subgraph Tier3["Tier 3: Executive Intelligence (Chief of Staff)"]
        COS["Chief of Staff Orchestrator"]
        IA["1. Investment Advisor<br/>(Capital ROI & Opportunity Cost)"]
        EC["2. Executive Coach<br/>(Socratic Query & Accountability)"]
        OM["3. Operations Manager<br/>(Feasibility & Sprints)"]
        DA["4. Devil's Advocate<br/>(Pre-Mortem & Blind Spots)"]
    end

    subgraph Tier4["Tier 4: Execution Engines"]
        OPS["Operations Engine (Tasks / Hierarchy / Rollback)"]
        FIN["Finances 2.0 Engine (Double-Entry Ledger)"]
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

### Tier 1: Strategic Constitution (`app/core/constitution.py`)
- **Role**: The enduring bedrock of the operator's personal and professional identity.
- **Contents**: Mission statement, 4 pillars of success, decision hierarchy, and guardrails.
- **Invariant**: Read-only for autonomous AI routines; mutates exclusively via explicit human ratification ceremonies (`ratify_amendment`).

### Tier 2: Strategic Portfolio & Capital Model (`app/core/portfolio.py`, `app/core/capital.py`)
- **Role**: Quantitative governance of resource allocation.
- **Contents**: Target versus actual allocation across holdings (Ocean, Coursework, Research, Health, Network); 7-Dimensional Capital Vector ($\mathbf{C}$).
- **Invariant**: Compares logged activity against declared targets to compute weekly Strategic Alignment Scores and detect drift.

### Tier 3: Executive Intelligence Layer (`app/executive/`)
- **Role**: Central reasoning, dilemma deliberation, and regret minimization.
- **Contents**: Chief of Staff orchestrator, 4 advisory minds (Investment Advisor, Coach, Operations Manager, Devil's Advocate), Opportunity CRM, and Decision Journal.
- **Invariant**: Read-only access to strategy; challenges assumptions and enforces 6-month prediction tracking.

### Tier 4: Execution Engines (`app/`)
- **Role**: Concrete state mutation, database writes, and external API integrations.
- **Contents**: Finances 2.0 (double-entry SQLite ledger), Notion Workspace Crawler, LeetCode / Curriculum Compiler, Knowledge Graph DB, and Rollback Service.
- **Invariant**: Guarantees zero stored financial balances, atomic rollbacks, and deterministic entity resolution.

---

## 3. End-to-End System Topology

```
┌───────────────────────────┐ ┌─────────────────────────────────────────────────────────────┐
│ WhatsApp (Meta Cloud API) │──┐ │                   FastAPI Webhook Server                    │
│     Telegram Bot API      │──┼─┼─▶ ┌─────────────────────────────────────────────────────┐ │
│   GitHub Push (LeetHub)   │──┤ │   │                 Persona & Fast-Path Router          │ │
│   REST API (/motion/*)    │──┘ │   └───────────┬──────────────┬──────────────┬───────────┘ │
└───────────────────────────┘    │               │              │              │             │
                                 │               ▼              ▼              ▼             │
                                 │        ┌───────────────┐┌────────────┐┌────────────────┐  │
                                 │        │   Executive   ││  Finance   ││   Ocean Core   │  │
                                 │        │ (Staff/Motion)││(Ledger OS) ││  (Execution)   │  │
                                 │        └───────┬───────┘└──────┬─────┘└────────┬───────┘  │
                                 │                │               │               │          │
                                 │   ┌────────────┴───────────────┴───────────────┴──────┐   │
                                 │   │ • Chief of Staff Council • Local SQLite Stores    │   │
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

## 4. Subsystem Communication Patterns

1. **Synchronous Ingress Pipeline**:
   - Inbound webhook received via FastAPI $\rightarrow$ Checked against regex fast-path $\rightarrow$ If no match, parsed via Gemini Stage 1 & 2 $\rightarrow$ Executed via domain module handler $\rightarrow$ Reply returned to chat webhook within SLA.
2. **Asynchronous Evidence Bus**:
   - Every completed task, logged expense, or code commit fires an event onto the internal `EventBus`.
   - Motion and Executive Runtime background subscribers ingest the event, update the World Model, compute capital delta ($\Delta \mathbf{C}$), and save atomic evidence items without blocking the chat response.
3. **Proactive Polling & Cron Schedulers**:
   - GitHub Actions / Render cron schedules invoke isolated runners (`cron/check_reminders.py`, `cron/weekly_digest.py`) that evaluate deadlines, runway thresholds, and decision review dates, broadcasting alerts via WhatsApp/Telegram.

---

## 5. Architectural Invariants Summary

- **Layer Hierarchy**: Lower tiers never override higher tiers; higher tiers never execute low-level mutations directly.
- **Dual-Storage Contract**: SQLite is the authoritative transaction store; Notion is the visual representation layer.
- **Auditability**: Every mutation produces a reversible audit token for instant rollback.
- **Bounded Context**: All conversational context is subject to strict 4-tier ambient memory triage with a 14-day rolling TTL on working memory.
