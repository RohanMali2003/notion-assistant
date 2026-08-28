# Capability: Executive Runtime

The Executive Runtime is the consolidated core engine governing strategic state, decision calibration, opportunity management, memory triage, and counterfactual regret minimization.

---

## 1. Purpose

The Executive Runtime (`app/executive/runtime.py`) serves as the central nervous system of Ocean. It unifies five critical strategic capabilities into a single, thread-safe, SQLite-backed runtime:
1. **Strategic Agenda Management** (The active top 5 battle priorities).
2. **Opportunity CRM** (VC-style deal and relationship tracking).
3. **Compounding Asset Ledger** (Technical, reputational, financial, biological leverage).
4. **Decision Journal & Calibration Loop** (Hypothesis tracking and 6-month post-mortems).
5. **Ambient Memory Triage & Aggressive Forgetting** (Zero-waste context lifecycle).

---

## 2. Philosophy

- **Optimizes For**:
  - High-conviction decision support and regret minimization.
  - Proportional communication (quiet execution for routine tasks, high-visibility alerts for asymmetric opportunities).
  - Strict thread safety and WAL concurrency on SQLite (`data/ocean.db`).
- **Intentionally Does NOT Optimize For**:
  - Chatty, unsolicited advice on minor tasks.
  - Opaque, un-auditable background state mutations.

---

## 3. Responsibilities

### In-Scope
- Managing the lifecycle and schemas of `data/ocean.db`.
- Calculating Counterfactual Regret Scores ($R = P(\text{Omission}) \times S \times I$).
- Triggering High-Conviction Proactive Interventions when critical opportunities risk decay.
- Evaluating pending Decision Journal entries due for 6-month calibration reviews.
- Purging expired working-memory events exceeding the 14-day TTL.

### Out-of-Scope
- Direct HTTP Notion client calls (delegated to `app/notion_client.py`).
- Double-entry ledger balance computation (delegated to `app/finance/ledger.py`).

---

## 4. Mental Model

Think of the Executive Runtime as an **Executive Chief of Staff operating with a 6-month memory horizon and an asymmetric upside radar**. It sits between the user's ambient messages and the system's databases, ensuring that every interaction advances the Strategic Agenda.

---

## 5. User Experience

- **High-Conviction Intervention**:
  ```
  🚨 High-Conviction Strategic Alert

  Opportunity: Prof. Emery Berger (Research RA in Systems)
  Assessment: High-leverage asymmetric opportunity identified. Immediate follow-up required.

  🎯 Lead Domino Next Action:
  Read Mesh paper by Friday and send 3-bullet technical takeaway.
  ```
- **Proactive Contact Query**:
  ```
  Operator: "Who should I meet this week?"
  Ocean: "🤝 High-Leverage Contacts to Engage (2):
  1. Prof. Emery Berger (UMass CICS) — Next: Send Mesh summary [Active]
  2. Dr. Alex Thorne (Google Brain) — Next: Follow up on MLSys paper [Expiring]"
  ```

---

## 6. Internal Flow

```mermaid
graph TD
    Msg["Incoming User Message"] --> Triage["Ambient Triage Analysis"]
    Triage --> EvalRegret{"Evaluate Regret Score (R >= 0.60?)"}
    
    EvalRegret -->|Yes (Asymmetric Risk/Opportunity)| Alert["Synthesize High-Conviction Alert & Pre-Draft Action"]
    EvalRegret -->|No| Store["Upsert to SQLite (CRM / Decisions / Assets)"]
    
    Store --> TriageLevel{"Triage Level?"}
    TriageLevel -->|DISCARD| Drop["0 Bytes Stored"]
    TriageLevel -->|WORKING_MEMORY| WriteEvt["Save to reality_events (14d TTL)"]
    TriageLevel -->|WORLD_MODEL| WriteWM["Permanent State Mutation"]
    
    Alert & WriteWM --> Response["Formulate Proportional Response"]
```

---

## 7. Subsystem Relationships

- **Chief of Staff**: The Executive Runtime supplies structured context (active agenda, CRM state, compounding assets) to the advisory minds during council deliberation.
- **Decision Journal**: Coordinates the 6-month calibration loop and stores post-mortem results.
- **Event Bus**: Ingests background events to keep the World Model synchronized with physical execution.

---

## 8. Data Model Summary (`data/ocean.db`)

| Table Name | Primary Role | Primary Key | Key Indexes |
| :--- | :--- | :--- | :--- |
| `strategic_agenda` | Top 5 battle priorities | `rank` (1–5) | `is_active` |
| `opportunity_crm` | VC-style relationship tracker | `id` (`crm_...`) | `status`, `updated_at` |
| `compounding_assets`| Leverage asset registry | `id` (`ast_...`) | `category` |
| `decision_journal` | Prediction & hypothesis journal | `id` (`dec_...`) | `review_date`, `status` |
| `reality_events` | 14-day working memory events | `id` (`evt_...`) | `timestamp`, `triage_level` |

---

## 9. Examples

### Good Example (Regret Minimization in Action)
```
User: "Met an engineer from Anthropic at a meetup, said they have open research internships for systems engineers."
Ocean: "🚨 High-Conviction Strategic Alert

Opportunity: Anthropic Systems Internship
Assessment: High-asymmetry career bet aligned with Agenda #1 (Career Optionality).

🎯 Lead Domino Next Action:
Connect on LinkedIn today with reference to the meetup conversation; send your Raft/profiler repository link."
```

---

## 10. Tradeoffs

- **Consolidated SQLite Service vs. Microservices**: Consolidating all executive state into a single thread-safe SQLite engine eliminates distributed transaction overhead and allows sub-millisecond ACID queries across the entire World Model.

---

## 11. Future Evolution

- **Automated Bayesian Calibration Updates**: Automatically adjusting the model's confidence weighting based on historical prediction accuracy.
