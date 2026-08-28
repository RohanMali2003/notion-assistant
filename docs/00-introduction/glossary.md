# Glossary

Canonical terminology and structural concepts used throughout the Ocean Operating System.

---

## Strategic & Governance Concepts

### Strategic Constitution (Tier 1)
The immutable bedrock document (`constitution.json`) defining the operator's core mission, the 4 pillars of success, and decision hierarchy. Read-only for autonomous routines; changes require explicit human ratification ceremonies (`ratify_amendment`).

### 7-Dimensional Capital Vector ($\mathbf{C}$)
A formal state vector tracking accumulated leverage across seven dimensions:
$$\mathbf{C} = [C_{\text{Technical}}, C_{\text{Financial}}, C_{\text{Social}}, C_{\text{Reputational}}, C_{\text{Knowledge}}, C_{\text{Execution}}, C_{\text{Health}}]$$
Logged activities act as transactions updating capital reserves and 7-day velocity.

### Strategic Portfolio (Tier 2)
The resource allocation model tracking target versus actual time/effort distribution across strategic holdings (e.g., Ocean Development, Systems Research, Coursework Mastery, Health & Stamina, Network Leverage).

### Strategic Agenda
The active battle plan containing the top 5 strategic priorities. Enforces high-conviction focus by requiring any new priority to displace an existing one.

### Compounding Asset Ledger
A registry of durable leverage assets (e.g., Flagship Portfolio Artifacts, Faculty Network, Liquid Runway, Biological Stamina) categorized into Technical, Reputational, Financial, Biological, and Institutional assets with active maintenance tracking.

### Opportunity CRM
A venture-capital style relationship and deal tracker categorizing key contacts and asymmetric opportunities across six lifecycle states: `Sleeping`, `Active`, `Blocked`, `Expiring`, `Won`, and `Lost`. Enforces a concrete "next move" and touchpoint cadence.

### Decision Journal
A structured record of high-stakes decisions capturing the rationale, rejected alternatives, underlying assumptions, and an explicit testable prediction. Enforces post-mortem review 6 months later to calibrate predictive accuracy.

### Calibration Loop
The closed-loop process of comparing historical Decision Journal predictions against actual real-world outcomes to calculate calibration error and eliminate cognitive biases.

---

## Executive Runtime Concepts

### Chief of Staff Orchestrator
The central executive intelligence layer that coordinates the 4 advisory minds, synthesizes multi-capital return matrices, and generates actionable executive directives.

### Four Advisory Minds (Executive Council)
1. **Investment Advisor**: Evaluates capital returns, asymmetric upside, and explicit opportunity costs.
2. **Executive Coach**: Socratic questioner surfacing underlying intent, cognitive energy, and running weekly reflection rituals.
3. **Operations Manager**: Evaluates calendar feasibility, deep focus-block requirements, and operational mechanics.
4. **Devil's Advocate**: Dedicated red-team role executing prospective-hindsight failure simulations (6-month pre-mortems).

### Ambient Triage
A single-pass classification mechanism evaluating incoming user messages for real-world state changes and routing them into `DISCARD`, `WORKING_MEMORY`, `WORLD_MODEL`, or `CONSTITUTION`.

### Counterfactual Regret Score ($R$)
A quantified metric estimating the long-term risk of inaction:
$$R = P(\text{Omission}) \times \text{Downside Severity} \times \text{Irreversibility}$$
Triggers high-conviction proactive alerts when critical opportunities risk expiration.

---

## Architecture & Storage Concepts

### World Model
The persistent, structured representation of external reality (people, financial balances, active initiatives, physical assets, academic milestones) stored locally in SQLite.

### Double-Entry Ledger (Finances 2.0)
An authoritative SQLite accounting engine enforcing debit-credit parity ($\sum \text{Dr} = \sum \text{Cr}$). Maintains zero stored balances; all account states are derived on demand from ledger views (`v_account_balances`).

### Discrete Runway Simulation
A day-by-day cash flow simulation engine that replays fixed obligations, stipend dates, credit card grace periods, and baseline burn rates to compute exact runway days to $0.

### 3-Tier Matcher
A multi-stage entity resolution pipeline:
1. **Tier 1 (Lexical)**: High-speed fuzzy string matching via RapidFuzz ($\ge 85\%$ threshold).
2. **Tier 2 (Semantic)**: Dense vector embeddings via `all-MiniLM-L6-v2` ($\ge 0.75$ cosine similarity).
3. **Tier 3 (Disambiguation)**: Interactive numbered disambiguation menu presented to the user when ambiguity persists.

### Rollback Service & Compound Rerouting
A transaction-level mutation recovery engine that enables instant single-word reverts (`"undo"`) and compound conversational corrections (*"No, delete those two tasks and put them in reading list"*).

### Fast-Path Engine
A regex-based bypass router that matches high-frequency deterministic queries (e.g., `"today"`, `"undo"`, `"capital"`, `"constitution"`) and returns responses with 0ms LLM latency.
