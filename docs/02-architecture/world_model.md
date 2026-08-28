# World Model

The Ocean World Model is the persistent, structured representation of the operator's physical, relational, financial, and strategic reality.

---

## 1. Purpose

LLM assistants frequently fail because they confuse conversational history with real-world state. If an operator discusses an idea for three days, a naive LLM assumes the project is active in the physical world.

The Ocean World Model maintains an authoritative boundary between **conversational discourse** and **verified physical reality**. It ensures Ocean reasons from ground-truth data: actual cash in bank accounts, active research commitments, verified relationship touchpoints, and completed milestones.

```mermaid
graph TD
    subgraph Discourse["Conversational Layer (Ephemeral)"]
        Chat["WhatsApp / Telegram Messages"]
        Noise["Banter, Brainstorming, Drafts"]
    end

    subgraph WorldModel["Ocean World Model (Authoritative State)"]
        CRM["Opportunity CRM (People & Deals)"]
        FIN["Double-Entry Ledger (Cash & Debts)"]
        AGENDA["Strategic Agenda (5 Battle Priorities)"]
        ASSETS["Compounding Asset Ledger (Leverage)"]
        GRAPH["Knowledge Graph (Entities & Relations)"]
    end

    Chat -->|Ambient Triage Engine| WorldModel
```

---

## 2. The 5 Core Pillars of the World Model

```mermaid
graph TD
    WM["Ocean World Model"] --> P1["1. People & Relationships<br/>(Opportunity CRM)"]
    WM --> P2["2. Active Campaign<br/>(Strategic Agenda)"]
    WM --> P3["3. Financial Reality<br/>(Double-Entry Ledger)"]
    WM --> P4["4. Leverage Capital<br/>(Compounding Asset Ledger)"]
    WM --> P5["5. Semantic Knowledge<br/>(Graph Memory DB)"]
```

### Pillar 1: People & Relationships (`opportunity_crm`)
- **Entities**: Professors, recruiters, startup founders, research collaborators.
- **Attributes**: Affiliation, strategic upside, relationship depth (`Cold`, `Warm`, `Trusted`, `Core Collaborator`), lifecycle status, next move, last touchpoint.
- **Invariant**: Every active contact must have a designated "next move" and touchpoint timestamp.

### Pillar 2: Active Campaign & Priorities (`strategic_agenda`)
- **Entities**: The top 5 battle priorities for the current 6-month horizon.
- **Attributes**: Rank (1–5), title, scope description, target horizon months, active flag.
- **Invariant**: Strict limit of 5 active items. Any new priority requires displacing an existing item.

### Pillar 3: Financial Reality (`journal_entries`, `accounts`)
- **Entities**: Bank checking accounts, credit cards, forex cards, roommate receivables, expense categories.
- **Attributes**: Authoritative double-entry postings, zero stored balances, day-by-day cash runway simulation.
- **Invariant**: Total debits equal total credits; net worth is invariant across transfers.

### Pillar 4: Leverage Capital (`compounding_assets`)
- **Entities**: Flagship systems portfolio, faculty network, financial runway, cognitive energy.
- **Attributes**: Category (Technical, Reputational, Financial, Biological, Institutional), current value summary, trend (`Compounding`, `Stable`, `At Risk`, `Degrading`), maintenance action.

### Pillar 5: Semantic Knowledge (`knowledge_nodes`, `relations`)
- **Entities**: High-level domain concepts, coursework topics, research papers, preferences.
- **Attributes**: Node type, lifecycle status (`Active`, `Superseded`, `Completed`, `Deprecated`), relational edges.

---

## 3. Evidence-Driven World Model Updates

The World Model is never modified by spontaneous LLM speculation. Mutations occur strictly through verified **evidence triggers**:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Dispatcher as Ambient Triage
    participant Exec as Executive Runtime
    participant WM as World Model (SQLite)

    User->>Dispatcher: "Met with Prof. Berger; agreed to read Mesh paper by Friday"
    Dispatcher->>Exec: Ingest Ambient Reality Event
    Exec->>WM: Upsert Opportunity CRM ('Prof. Berger', Status: 'Active', LastTouch: TODAY)
    Exec->>WM: Create Task ('Read Mesh paper', Tag: 'Research', Due: Friday)
    WM-->>User: "Updated Opportunity CRM & Scheduled Task."
```

---

## 4. State Synchronization: SQLite vs. Notion

To combine local transactional safety with rich visual dashboards, Ocean divides responsibilities between SQLite and Notion:

| Domain | Authoritative Master | Visual View Layer | Synchronization Mechanism |
| :--- | :--- | :--- | :--- |
| **Double-Entry Ledger** | SQLite (`ocean_finances.db`) | Notion Transactions DB | Async one-way push of reconciled postings |
| **Opportunity CRM** | SQLite (`ocean.db`) | Notion Contacts View | Query on demand via chat / API |
| **Tasks & Hierarchy** | Notion Tasks Tracker DB | SQLite Cache | Real-time Notion API CRUD with local cache |
| **Knowledge Graph** | SQLite (`ocean_graph.db`) | Notion Subjects/Resources DB | Bidirectional entity linking |
| **Constitution** | Disk (`constitution.json`) | Notion Identity Page | Version-controlled JSON file with audit log |

---

## 5. Lifecycle & Retention

- **High-Integrity State**: Permanent retention across SQLite tables with Write-Ahead Logging (WAL) and automatic point-in-time backups.
- **Touchpoint Decay**: CRM entries without touchpoints for $>60\text{ days}$ transition from `Active` to `Sleeping` or `Expiring`.
- **Node Supersession**: When a knowledge graph entity is updated (*"I moved to UMass"*), the previous state (*"Undergrad in India"*) is marked `Superseded` rather than deleted, preserving historical provenance.
