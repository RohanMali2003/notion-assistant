# Design Goals

Ocean's engineering and product architecture is designed around six non-negotiable design goals. Every feature, database table, and agent prompt is evaluated against these benchmarks.

---

## 1. Primary Design Goals

```mermaid
graph TD
    DG1["1. Decision Quality & Calibration"] --> Core["Ocean Design Goals"]
    DG2["2. Asymmetric Opportunity Capture"] --> Core
    DG3["3. Frictionless Ambient Ingress"] --> Core
    DG4["4. Double-Entry Financial Integrity"] --> Core
    DG5["5. Cognitive Momentum Protection"] --> Core
    DG6["6. Constitutional Invariant Alignment"] --> Core
```

### Goal 1: Compounding Decision Quality
- **Target**: Close the feedback loop on strategic decisions.
- **Metric**: Brier score and directional accuracy on 6-month Decision Journal forecasts; 100% of major commitments recorded with explicit hypotheses and rejected alternatives.
- **Mechanism**: The [Decision Journal](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/decision_journal.md) records decisions with testable predictions, underlying assumptions, and a mandatory 6-month post-mortem review date.

### Goal 2: Asymmetric Opportunity Capture
- **Target**: Identify and advance high-leverage professional, research, and technical opportunities before they decay.
- **Metric**: Zero high-value relationships decaying into `Lost` status; average follow-up latency $<24\text{ hours}$ for high-upside contacts.
- **Mechanism**: The [Opportunity CRM](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/opportunity_crm.md) tracks contacts across lifecycle states (`Sleeping`, `Active`, `Blocked`, `Expiring`, `Won`, `Lost`) and enforces a concrete "next move" for every active entity.

### Goal 3: Zero-Friction Ambient Ingress
- **Target**: Eliminate the cognitive barrier to capturing tasks, thoughts, expenses, and relationship updates.
- **Metric**: $<5\text{ms}$ latency for fast-path commands; $<1.5\text{s}$ end-to-end response time for multimodal Gemini parses over WhatsApp/Telegram; 0 required UI form fields.
- **Mechanism**: Two-stage intent classification, regex fast-path bypasses, perceptual image hashing for receipt scanning, and WhatsApp/Telegram webhook ingress.

### Goal 4: Mathematical Financial Integrity
- **Target**: Absolute accuracy in personal cash flow, multi-currency accounting, and runway estimation.
- **Metric**: $\sum \text{Debits} \equiv \sum \text{Credits}$ across all transactions; 0 stored balances; exact day-by-day simulated runway days to $0.00.
- **Mechanism**: The [Finances 2.0 Engine](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/finances.md) maintains an authoritative SQLite double-entry ledger with automated roommate bill splitting and greedy debt simplification.

### Goal 5: Cognitive Momentum & Sustainability Protection
- **Target**: Safeguard deep technical focus and prevent burnout caused by context switching.
- **Metric**: Alerting when context switching spans $\ge 3$ unrelated domains in a single session; detecting fatigue when high-intensity load spans $\ge 5$ consecutive days.
- **Mechanism**: The [Cognitive Energy Monitor](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/momentum_engine.md) tracks session timestamps, calculates `FatigueRiskScore` and `FlowVsThrashRatio`, and injects decompression buffers into weekly plans.

### Goal 6: Invariant Strategic Alignment
- **Target**: Prevent subtle, incremental goal drift away from primary career objectives.
- **Metric**: Weekly Strategic Alignment Index $\ge 70\%$; zero autonomous AI mutations to core mission.
- **Mechanism**: The [Strategic Constitution](file:///c:/Users/rohan/Projects/notion-assistant/docs/00-introduction/principles.md) and [Strategic Portfolio Engine](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/strategic_agenda.md) continuously compare logged time/effort allocations against declared targets.

---

## 2. Anti-Goals (What Ocean Explicitly Refuses to Do)

1. **Refuses to be a generic note-taking application**: Ocean does not support unstructured document hoarding. Documents in Notion are treated as structured database records or active syllabi.
2. **Refuses to maximize screen time**: Success is measured by how quickly the operator leaves the chat and returns to deep work.
3. **Refuses to provide sycophantic validation**: The Executive Staff includes a dedicated [Devil's Advocate](file:///c:/Users/rohan/Projects/notion-assistant/docs/02-architecture/reasoning_engine.md) specifically designed to red-team proposals and identify blind spots.
4. **Refuses to store unprovable balances**: Ocean will never store a static `current_balance = $5,000` field. All balances must be provable via an append-only transaction journal.

---

## 3. Tradeoffs & Design Decisions

| Decision | Tradeoff Chosen | Rejected Alternative |
| :--- | :--- | :--- |
| **Conversational Interface** | Low visual dashboard density; high capture speed and ubiquitous mobile access. | Complex React/Electron desktop dashboard with dozens of form inputs. |
| **Local SQLite as Source of Truth** | Server-bound database requiring local backups and migrations. | Storing computed state directly in Notion databases (slow, rate-limited, weak transactional guarantees). |
| **Two-Stage Intent Parsing** | Two LLM invocations for complex queries; guaranteed schema adherence. | Single giant system prompt attempting to classify 20 modules simultaneously (prone to hallucination). |
| **Immutable Constitution** | Manual human ratification required for identity changes. | Autonomous LLM self-updating mission based on recent user messages. |
