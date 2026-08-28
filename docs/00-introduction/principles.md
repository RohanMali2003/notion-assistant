# Principles

The architectural integrity of Ocean is governed by seven non-negotiable principles. These principles override implementation convenience and guide all future system evolution.

---

## 1. Deterministic Provenance Pipeline

In Ocean, recommendations are never generated directly from unstructured conversational vibes. Reasoning follows a strict, unidirectional 4-stage pipeline:

```mermaid
graph LR
    F["Facts / Evidence"] -->|Ingested Events| O["Observations"]
    O -->|Synthesized Patterns| C["Conclusions"]
    C -->|Grounded Inferences| R["Recommendations"]
```

1. **Facts / Evidence**: Raw, verified atomic events (e.g., *“Logged 18 hours across CS 677 and CS 690A between Aug 20–25”* or *“Posted $45 transaction at Stop & Shop”*).
2. **Observations**: Statistically or temporally aggregated trends across 3d/7d/14d sliding windows (e.g., *“Coursework absorbed 72% of total effort over the past 7 days”*).
3. **Conclusions**: High-confidence causal hypotheses derived from observations (e.g., *“Flagship Systems Portfolio milestone has stalled due to academic overload”*).
4. **Recommendations**: Concrete, actionable guidance derived strictly from conclusions (e.g., *“Defer non-essential reading assignments to unblock 6 hours of Raft implementation”*).

**Invariant**: No layer may skip an intermediate stage. A recommendation without a supporting conclusion, or a conclusion without supporting observations and evidence, is architecturally invalid.

---

## 2. Strict Separation of Strategy and Execution

Strategy and execution require fundamentally different cognitive postures. Merging them creates bloated prompts and degraded reasoning.

```mermaid
graph TD
    User["Operator Ingress"] --> Router["Persona / Stage 1 Router"]
    Router -->|Strategy Persona (@motion / @council)| Strat["Strategic Intelligence (Tier 1-3)"]
    Router -->|Execution Ingress (Fast-Paths / Tasks / Finance)| Exec["Execution Engines (Tier 4)"]

    subgraph Strat["Strategic Mentorship & Council"]
        S1["Chief of Staff"]
        S2["Investment Advisor"]
        S3["Devil's Advocate"]
        S4["Executive Coach"]
    end

    subgraph Exec["Execution & Storage"]
        E1["Notion API Client"]
        E2["Double-Entry SQLite Ledger"]
        E3["Knowledge Graph"]
        E4["Workspace Crawler"]
    end
```

- **Strategic Personas (`@motion`, `@council`, `Executive Staff`)**: Own long-term trajectory evaluation, bottleneck identification, critical path analysis, and pre-mortems. They operate in a **read-only** capacity over the World Model. They are strictly forbidden from creating tasks, modifying databases, or executing code.
- **Execution Engines**: Own task lifecycle mutations, double-entry financial journal postings, LeetCode synchronization, and workspace tree navigation. They execute directives but do not generate unbounded strategic unsolicited advice.

---

## 3. Absolute Human Authority

Ocean acts as an elite Chief of Staff and strategic sparring partner, not an autonomous agent that acts without consent.

- **Challenge, Never Override**: Ocean aggressively surfaces trade-offs, identifies blind spots, and highlights opportunity costs. However, the operator retains final authority on all decisions.
- **Formal Ratification Ceremonies**: The Tier 1 Strategic Constitution cannot be modified autonomously by an LLM prompt. Any amendment requires a formal human ratification ceremony (`ratify_amendment`) with immutable audit logging.
- **Explicit Confirmation Guardrails**: Irreversible actions (financial debt clearances, large transfers, bulk task deletions) require explicit human confirmation.

---

## 4. Memory Triage & Aggressive Forgetting

Unbounded context accumulation leads to catastrophic prompt pollution and hallucination. Ocean categorizes all incoming information into four mutually exclusive triage tiers:

```mermaid
graph TD
    Input["Incoming User Reality Event"] --> Triage{"Ambient Triage Engine"}
    Triage -->|Trivial banter / ack| D["1. Ephemeral Discard (Dropped Immediately)"]
    Triage -->|Active sprint context| WM["2. Working Memory (14-Day Rolling TTL)"]
    Triage -->|State change: people, finance, assets| MOD["3. World Model (Persistent SQLite)"]
    Triage -->|Identity, mission, invariants| C["4. Constitution (Ratified Disk Storage)"]
```

- **Discard**: 0-byte retention. Ephemeral chatter is dropped immediately.
- **Working Memory**: Retained in SQLite for 14 days to provide conversational context, then automatically purged by background vacuum routines.
- **World Model**: High-integrity structured entities (Opportunity CRM, Decision Journal, Compounding Assets, Double-Entry Accounts) stored permanently in local SQLite databases.
- **Constitution**: Enduring bedrock stored in versioned JSON with append-only audit history.

---

## 5. Asymmetric Bet Recognition & Regret Minimization

Ocean filters opportunities through an asymmetric return lens. When an opportunity presents 10x upside with bounded downside, Ocean escalates it immediately.

The Executive Runtime computes an explicit **Counterfactual Regret Score ($R$)**:

$$R = P(\text{Omission}) \times \text{Downside Severity} \times \text{Irreversibility}$$

When $R$ exceeds critical thresholds, Ocean triggers a **High-Conviction Proactive Intervention**, pre-drafting the highest-leverage next move to prevent strategic inaction.

---

## 6. Double-Entry Accounting Parity

Financial stability is the foundation of cognitive freedom and career optionality. Ocean enforces strict double-entry bookkeeping across all accounts:

$$\sum \text{Debits} = \sum \text{Credits}$$

- **Zero Stored Balances**: Account balances are never stored as static integer or float columns. All balances are computed dynamically from transaction journals via SQL views (`v_account_balances`).
- **Net-Worth Invariance**: Internal transfers between liquid accounts (e.g., Checking $\rightarrow$ Forex) strictly preserve total equity.
- **Discrete Event Simulation**: Runway is computed by replaying fixed commitments, recurring stipends, and variable daily burn day-by-day until cash reaches zero.

---

## 7. Fail-Safe Execution & Zero-Latency Fast Paths

Operator interaction must be resilient, instant, and forgiving:

- **0ms Regex Fast-Paths**: Deterministic queries (e.g., `"today"`, `"undo"`, `"capital"`) bypass LLM inference entirely, responding in under 5 milliseconds.
- **Instant Rollback**: Every state mutation produces a reversible audit token. Typing `"undo"` or `"revert"` immediately cancels the prior operation.
- **Compound Intent Resolution**: Multi-step natural language corrections (e.g., *"No, delete those two tasks and put them in my reading list instead"*) execute as an atomic sequence of rollbacks and reroutes.
