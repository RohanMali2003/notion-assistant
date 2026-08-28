# Interaction Model

Ocean uses an ambient, zero-friction conversational interaction model designed to eliminate administrative overhead while ensuring mathematical and structural rigor.

---

## 1. Multi-Channel Ingress Topology

The operator interacts with Ocean through three primary ingress vectors:

```mermaid
graph TD
    subgraph Ingress["Operator Ingress Channels"]
        WA["WhatsApp Cloud API (Meta)"]
        TG["Telegram Bot API"]
        GH["GitHub Push Webhook (LeetHub)"]
        REST["REST API (/motion/*)"]
    end

    subgraph Router["Persona & Dispatch Router"]
        FP{"0ms Fast-Path Check"}
        P{"Persona Prefix Check (@motion / @council)"}
        S1["Stage 1: Module Classifier"]
    end

    subgraph Handlers["Execution Handlers"]
        H_FP["Fast-Path Engine (<5ms)"]
        H_Strat["Strategic Council Engine"]
        H_Exec["Tier 4 Execution Handlers"]
    end

    WA --> FP
    TG --> FP
    REST --> H_Strat
    GH --> H_Exec

    FP -->|Match (today/undo/capital)| H_FP
    FP -->|No Match| P

    P -->|Matched Prefix| H_Strat
    P -->|Default Message| S1
    S1 --> H_Exec
```

---

## 2. Ingress Protocols & SLAs

| Channel | Primary Use Case | Ingress Latency SLA | Fallback Policy |
| :--- | :--- | :--- | :--- |
| **WhatsApp** | Primary daily messaging, receipt photos, mobile fast-paths | $<1.5\text{s}$ (NLP) / $<5\text{ms}$ (Fast-path) | Meta 24-Hour Utility Template fallback |
| **Telegram** | Secondary channel, long-form research digests, backup alerting | $<1.2\text{s}$ (NLP) / $<5\text{ms}$ (Fast-path) | Direct Markdown message broadcast |
| **GitHub Webhook** | Automated LeetCode practice solution review (via LeetHub) | $<2.5\text{s}$ async review | WhatsApp practice feedback digest |
| **REST API** | Programmatic scenario simulation and milestone management | $<200\text{ms}$ | Standard HTTP status codes + JSON |

---

## 3. Persona Routing System

The routing layer—not the LLM—decides which cognitive posture handles a request:

```
[ Incoming Message ]
         │
         ├── Starts with "council " or "@council" ──▶ Executive Council Deliberation (Chief of Staff)
         ├── Starts with "motion " or "@motion"   ──▶ Strategic Mentorship Persona (Read-Only)
         └── Default natural language text         ──▶ Two-Stage Ocean Execution Pipeline
```

- **`@motion`**: Activates strategic trajectory analysis, energy monitoring, or milestone critical path queries. Modifying tools are disabled at the dispatch layer.
- **`@council`**: Convenes the full Executive Council (Investment Advisor, Coach, Operations Manager, Devil's Advocate) for multi-agent synthesis.
- **Default Ingress**: Evaluates intent against the 15 supported execution modules (Tasks, Finances, LeetCode, Learning, Knowledge Graph, etc.).

---

## 4. 0ms Fast-Paths vs. Two-Stage Natural Language Parsing

To guarantee sub-second performance for high-frequency queries, Ocean bypasses LLM inference entirely for deterministic keyword commands:

```mermaid
graph TD
    Input["User Message"] --> Regex{"Regex Fast-Path Match?"}
    Regex -->|"^today$"| R1["Query Notion Tasks for Current Date (<5ms)"]
    Regex -->|"^undo$|^revert$"| R2["Rollback Last Database Mutation (<5ms)"]
    Regex -->|"^capital$"| R3["Fetch 7-Capital Vector from SQLite (<5ms)"]
    Regex -->|"^constitution$"| R4["Load Tier 1 Constitution (<2ms)"]
    Regex -->|"^portfolio$"| R5["Compute Strategic Allocation Drift (<5ms)"]
    Regex -->|No Match| Stage1["Stage 1: Gemini Module Classification (~400ms)"]
    Stage1 --> Stage2["Stage 2: Pydantic Schema Extraction (~600ms)"]
    Stage2 --> Execute["Execute Handler & Reply (~100ms)"]
```

---

## 5. Multimodal Vision Ingress

When the operator sends an image (receipt photo, whiteboard architecture diagram, handwritten notes), Ocean routes the binary media through Gemini Vision:

1. **Perceptual Deduplication**: Computes a 64-bit difference hash (`dHash`) against previously processed receipts to prevent accidental double-billing.
2. **Structural Extraction**:
   - **Receipts**: Merchant, total amount, transaction date, payment account, and individual line items.
   - **Whiteboards/Notes**: Core architectural concepts, extracted action items, and knowledge graph entities.
3. **Execution & Confirmation**: Balanced double-entry transactions are posted immediately, returning a breakdown summary.

---

## 6. Proactive Outbound Messaging & Meta 24-Hour Policy

Meta Cloud API restricts outbound free-form messages to a 24-hour window from the user's last inbound message. Ocean dynamically manages this constraint:

```mermaid
graph TD
    Alert["Outbound Alert Triggered (Cron / Proactive Intervene)"] --> Check{"Within 24h Window?"}
    Check -->|Yes| Direct["Send Direct Rich Markdown WhatsApp Message"]
    Check -->|No| Template["Send Approved Meta Utility Template with Parameters"]
    Template --> WaitUser["User Taps Template or Replies"]
    WaitUser --> Direct
```

---

## 7. Interactive Disambiguation & Fallbacks

When an operator references an ambiguous entity (e.g., *"Mark Distributed Systems task done"* when multiple matching tasks exist), Ocean avoids guessing:

```
Ocean: "Found 2 matching tasks for 'Distributed Systems':
1. CS 677: Distributed Systems Lab 2 [Due Tomorrow]
2. Read Distributed Systems Chapter 4 [Due Next Week]

Reply with the number (e.g. '1') to complete."
```

When the operator replies `"1"`, Ocean's ordinal resolver catches the single digit and executes the targeted action immediately.

---

## 8. Rollbacks & Compound Corrections

Ocean treats mistakes gracefully. Operators can undo actions or correct and reroute in one atomic message:

- **Single Undo**:
  ```
  Operator: "undo"
  Ocean: "↩️ Rolled back: Deleted task 'Submit scholarship app'."
  ```
- **Compound Correction**:
  ```
  Operator: "No, delete those two tasks and put them in my Reading List instead"
  Ocean: "↩️ Rolled back 2 created tasks.
  📚 Added 'The Pragmatic Programmer' and 'Designing Data-Intensive Applications' to Reading List database."
  ```
