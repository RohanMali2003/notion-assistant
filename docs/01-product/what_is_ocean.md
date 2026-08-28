# What is Ocean?

Ocean is a personal **decision and opportunity operating system**. It combines double-entry financial accounting, capital allocation modeling, strategic relationship management, structured decision journals, and hierarchical task execution into an ambient conversational interface.

---

## 1. Purpose

High-agency software engineers, researchers, and technical founders do not suffer from a lack of to-do lists. They suffer from:
1. **Misallocated Capital**: Spending scarce hours on linear, low-return compliance tasks while starving asymmetric career bets.
2. **Uncalibrated Intuition**: Making high-stakes commitments without recording explicit predictions or reviewing outcomes months later.
3. **Decaying Networks**: Allowing high-value mentors, professors, and collaborators to slip into inactivity due to a lack of systematic touchpoint tracking.
4. **Financial Fog**: Managing cash across multiple currencies and accounts without an exact, day-by-day simulated runway calculation.
5. **Tool Fragmentation**: Context-switching between separate apps for tasks, notes, finance, and code practice.

Ocean solves these problems by unifying strategic intelligence, financial accounting, and daily execution into a single, cohesive operating system governed by an immutable Strategic Constitution.

```mermaid
graph TD
    subgraph Fragmented["The Fragmented State (Legacy)"]
        F1["Task App (Checklists)"]
        F2["Notes App (Hoarding)"]
        F3["Spreadsheets (Manual Balances)"]
        F4["Chatbot (Agreeable Advice)"]
    end

    subgraph Unified["Ocean Operating System"]
        O1["Tier 1: Strategic Constitution"]
        O2["Tier 2: Capital Vector & Portfolio"]
        O3["Tier 3: Executive Staff (Chief of Staff & Council)"]
        O4["Tier 4: Execution Engines (Finances, Tasks, CRM, Graph)"]
        O1 --> O2 --> O3 --> O4
    end
```

---

## 2. Philosophy

Ocean is explicitly defined by what it optimizes for and what it intentionally rejects:

- **Optimizes For**:
  - Compounding judgment through closed-loop decision calibration.
  - Multi-capital returns ($\Delta \text{Technical}, \Delta\text{Reputational}, \Delta\text{Financial}, \Delta\text{Health}$).
  - Asymmetric opportunity detection and immediate lead-domino action pre-drafting.
  - Mathematical integrity in finances via strict double-entry ledger bookkeeping.
  - Zero-latency conversational capture over WhatsApp and Telegram.
- **Intentionally Rejects**:
  - Unbounded raw text accumulation and read-later cemeteries.
  - Measuring success by daily task volume or checklist throughput.
  - Sycophantic, agreeable chatbot advice that avoids surfacing hard trade-offs.
  - Storing static account balances without transactional provenance.

---

## 3. Responsibilities & Boundaries

### Inside Ocean's Responsibility
- Maintaining the **Strategic Agenda** (the top 5 active battle priorities).
- Tracking relationships, introductions, and next moves via the **Opportunity CRM**.
- Hosting the **Decision Journal** and enforcing 6-month post-mortem calibration reviews.
- Governing the **7-Dimensional Capital Vector** and detecting allocation drift across portfolio holdings.
- Managing double-entry accounting, discrete runway simulations, and roommate expense splitting.
- Reviewing LeetCode solutions pushed via GitHub and classifying problems against NeetCode 150/250.
- Providing 0ms regex fast-paths, instant transaction rollbacks, and compound intent corrections.

### Outside Ocean's Responsibility
- Unstructured, unindexed document dumping (Notion is used strictly as a structured view layer).
- Social media content scheduling or marketing automation.
- Autonomous execution of unconfirmed financial transfers or external emails.
- Acting as a generic web search replacement.

---

## 4. Mental Model

Think of Ocean as an **Executive Chief of Staff with a Double-Entry Ledger and a Venture Capital CRM**.

```
┌─────────────────────────────────────────────────────────────┐
│                      Operator (You)                         │
└──────────────────────────────┬──────────────────────────────┘
                               │ Ambient WhatsApp / Telegram
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Chief of Staff Orchestrator                 │
├──────────────────────────────┬──────────────────────────────┤
│ • Strategic Constitution     │ • 7-Capital Vector Ledger    │
│ • Opportunity CRM (Network)  │ • Decision Journal (6mo loop)│
│ • Double-Entry Finances 2.0  │ • Tier 4 Execution Engines   │
└─────────────────────────────────────────────────────────────┘
```

You do not "manage" Ocean. You brief it, consult it, and log evidence to it. When an important decision arises, you convene the Executive Council (`"council Should I join Lab X?"`). When spending money, you log it conversationally (`"spent $45 at Stop & Shop on groceries using Chase"`). When an important contact surfaces, Ocean logs them to your Opportunity CRM and suggests the lowest-friction, highest-leverage next move.

---

## 5. User Experience & Expectations

The operator interacts with Ocean through natural language messages, voice notes, and images on WhatsApp and Telegram.

### What the Operator Should Expect:
- **Instantaneous Feedback**: Fast-paths (`"today"`, `"undo"`, `"capital"`) resolve in $<5\text{ms}$; complex Gemini parsing resolves in $<1.2\text{s}$.
- **Proactive High-Conviction Alerts**: Ocean interrupts only when an asymmetric opportunity is identified or when strategic drift/fatigue threatens a critical path.
- **Relentless Focus on Leverage**: When asking Ocean for guidance, it highlights opportunity costs (*"Spending 15 hours here will delay your Systems Portfolio milestone by 2 weeks"*).

### What the Operator Never Needs to Think About:
- Database IDs, Notion block structures, or JSON schemas.
- Reconciling account balances (derived automatically via double-entry views).
- Manually purging old conversational history (handled automatically by 14-day working memory triage).

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Router as Ingress & Fast-Path Router
    participant LLM as Stage 1 & 2 Parsers
    participant Runtime as Executive Runtime
    participant Engines as Tier 4 Execution (Ledger / Notion / Graph)

    User->>Router: "Spent $35 on lunch with Rehan, I paid with Discover"
    alt Fast-Path Match
        Router-->>User: Instant 0ms response (e.g. today / undo)
    else Natural Language Parse
        Router->>LLM: Classify Module & Extract Schema
        LLM-->>Router: FinanceActionAnalysis (Split, Merchant, Amount)
        Router->>Runtime: Ambient Triage (World Model State Change)
        Runtime->>Engines: Post Balanced Journal & Create Receivable
        Engines-->>Router: Transaction Confirmation & Net Balances
        Router-->>User: "✅ Recorded $35.00 at Lunch. Rehan owes you $17.50."
    end
```

---

## 7. Subsystem Relationships

- **Executive Runtime** $\leftrightarrow$ **Strategic Agenda**: Evaluates every incoming task and CRM contact against the active top 5 priorities.
- **Decision Journal** $\leftrightarrow$ **World Model**: High-conviction decisions mutate the World Model and schedule future calibration triggers.
- **Finances 2.0** $\leftrightarrow$ **Capital Ledger**: Liquid runway calculations feed directly into the Financial dimension of the 7-Capital Vector.
- **Notion** $\leftrightarrow$ **SQLite**: SQLite acts as the authoritative local source of truth; Notion acts as the rich visual view layer.

---

## 8. Data Model Summary

Ocean maintains structured, relational entities across SQLite databases (`ocean.db`, `ocean_finances.db`, `ocean_graph.db`) and JSON configuration files:

| Entity | Primary Storage | Key Fields | Retention Policy |
| :--- | :--- | :--- | :--- |
| **Strategic Constitution** | `data/motion/constitution.json` | Mission, 4 Success Pillars, Decision Hierarchy, Audit Log | Permanent (Immutable without formal ratification) |
| **Strategic Agenda** | `data/ocean.db` (`strategic_agenda`) | Rank (1–5), Title, Description, Horizon Months, Is Active | Active until explicitly displaced |
| **Opportunity CRM** | `data/ocean.db` (`opportunity_crm`) | Person/Org, Affiliation, Upside, Status, Next Move, Last Touch | Permanent with active touchpoint decay |
| **Decision Journal** | `data/ocean.db` (`decision_journal`) | Decision, Rationale, Assumptions, Prediction, Confidence, Review Date | Permanent with 6-month calibration review |
| **Compounding Assets** | `data/ocean.db` (`compounding_assets`) | Name, Category, Current Strength, Trend, Maintenance Action | Permanent with weekly trend updates |
| **Double-Entry Journal** | `data/ocean_finances.db` (`journal_entries`) | Entry ID, Account ID, Amount, Entry Type (DR/CR), Idempotency Key | Permanent append-only ledger |

---

## 9. Examples

### Good Interaction
```
User: "Met Prof. Berger today about memory profiling research. He suggested reading the Mesh paper and reaching out next week."
Ocean: "🔍 Opportunity CRM Updated: Prof. Berger (UMass CICS)
- Potential Upside: Research RA in Systems / Flagship Rec Letter
- Relationship Depth: Warm
- Linked Agenda: #1 Secure Elite Systems Research Position

🎯 Recommended Next Move:
Read the Mesh paper by Friday, write a 3-bullet technical takeaway, and email Prof. Berger on Monday morning.

(Logged task: 'Read Mesh paper #Research due Friday')"
```

### Bad Interaction (Anti-Pattern Prevented by Ocean)
```
User: "Save this note: met professor berger memory profiler mesh paper reach out."
Legacy App: "Saved to Notes folder." (Lost in note cemetery forever)
```

---

## 10. Tradeoffs

1. **Structured Rigor vs. Unconstrained Chat**: Ocean enforces structured Pydantic extraction. While this prevents free-form rambling, it guarantees that all logged data is actionable and queryable.
2. **Local SQLite vs. Cloud Multi-Device Sync**: High-integrity state is stored locally in SQLite on the host server. Notion serves as the remote view layer, trading distributed multi-master writes for absolute local transactional consistency.
3. **Strict Invariant Ratification vs. AI Self-Mutation**: The Strategic Constitution cannot be changed by the AI, requiring manual operator ratification. This prevents insidious goal drift.

---

## 11. Future Evolution

- **Multi-Modal Voice Ingress**: Real-time asynchronous voice note synthesis and ambient transcription directly into the Executive Runtime.
- **Cross-Initiative Critical Path Simulation**: Graph neural network modeling of academic, career, and research dependency chains.
- **Automated Reciprocal Outreach**: Proactive drafting of follow-up emails for Opportunity CRM contacts entering the `Expiring` lifecycle state.
