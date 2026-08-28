# Decision Operating System

Ocean is architected from the ground up as a **Decision Operating System**. It rejects the premise that personal software should merely record activity; it provides the cognitive infrastructure to make, journal, stress-test, and calibrate high-stakes decisions under uncertainty.

---

## 1. Why Decision Quality Compounds

In engineering, systems architecture, and research, career velocity is not determined by the hours spent on routine execution. It is determined by the **expected value of irreversible decisions**:
- Which research advisor or lab to join.
- Which technology stack to master for a decade-scale campaign.
- Which lucrative but dead-end job offers to decline.
- How to allocate liquid capital to maximize runway and autonomy.

A $10\%$ improvement in decision quality compounds exponentially over a 10-year horizon.

```mermaid
graph TD
    subgraph DecisionCycle["The Closed-Loop Decision Cycle"]
        D1["1. Decision Dilemma"] --> D2["2. Multi-Mind Council Deliberation"]
        D2 --> D3["3. Pre-Mortem & Assumption Extraction"]
        D3 --> D4["4. Journaling Testable Forecasts"]
        D4 --> D5["5. Physical Execution & Real-World Latency (6mo)"]
        D5 --> D6["6. Post-Mortem Calibration Review"]
        D6 -->|Calibrates Judgment & Intuition| D1
    end
```

---

## 2. Hypothesis Formulation & Prospective Pre-Mortems

Before any major commitment is recorded, Ocean's **Devil's Advocate** runs a prospective pre-mortem:

> *"Imagine it is six months from today. You made this decision, and it failed catastrophically. What went wrong?"*

By forcing the operator to reason backward from an assumed failure state, Ocean neutralizes confirmation bias and identifies hidden failure modes:
1. **Unstated Assumptions**: Premises that must hold true for the decision to succeed (e.g., *"The lab will provide compute credits"* or *"Coursework will require $<15\text{h/week}$"*).
2. **Hidden Bottlenecks**: Dependency on third parties with misaligned incentives.
3. **Capacity Cannibalization**: The projects and leverage assets that will be starved of time to fund this commitment.

---

## 3. The Decision Journal Schema

Every formal decision captured by the Executive Runtime is stored in the local SQLite table `decision_journal`:

```mermaid
classDiagram
    class DecisionJournalEntry {
        +String id
        +String decision
        +String strategic_agenda_item
        +String reason
        +List~String~ alternatives_rejected
        +List~String~ underlying_assumptions
        +String prediction
        +Confidence confidence
        +ISOString created_at
        +ISOString review_date
        +String outcome_post_mortem
        +ReviewStatus status
    }
    class Confidence {
        <<enumeration>>
        HIGH
        MEDIUM
        LOW
    }
    class ReviewStatus {
        <<enumeration>>
        PENDING_REVIEW
        REVIEWED
        CANCELLED
    }
    DecisionJournalEntry --> Confidence
    DecisionJournalEntry --> ReviewStatus
```

### Schema Fields & Purpose
- `decision`: Crisp one-sentence statement of the choice made.
- `strategic_agenda_item`: The active battle priority this choice serves.
- `reason`: The primary thesis and expected capital return.
- `alternatives_rejected`: Explicit log of other options considered and why they were declined (prevents hindsight revisionism).
- `underlying_assumptions`: Testable conditions required for success.
- `prediction`: Explicit, falsifiable forecast of what physical reality will look like at the review date.
- `confidence`: Subjective probability at decision time (`HIGH` $\sim 90\%$, `MEDIUM` $\sim 70\%$, `LOW` $\sim 50\%$).
- `review_date`: Calibration review milestone (default: $+180\text{ days}$).

---

## 4. The 6-Month Closed-Loop Calibration

Human intuition fails because people forget why they made past decisions and retroactively adjust their memories to align with whatever happened.

Ocean enforces an unalterable audit trail:
1. **Automated Trigger**: When `review_date <= TODAY`, Ocean flags the decision during the Sunday Executive Review.
2. **Blind Outcome Audit**: Ocean displays the original decision, rationale, and prediction, asking the operator to record what actually occurred.
3. **Calibration Metric**: Over multiple cycles, Ocean computes calibration accuracy:
   - Are $90\%$ confidence predictions coming true $90\%$ of the time?
   - Is the operator systematically over-optimistic about project timelines?

---

## 5. Dialectical Multi-Mind Council

Rather than relying on a single general-purpose LLM prompt, high-stakes decisions are debated by four distinct advisory personas:

```mermaid
graph TD
    User["Strategic Dilemma"] --> CoS["Chief of Staff Orchestrator"]
    CoS --> IA["1. Investment Advisor<br/>(Capital ROI & Opportunity Cost)"]
    CoS --> EC["2. Executive Coach<br/>(Socratic Intent & 6 Questions)"]
    CoS --> OM["3. Operations Manager<br/>(Feasibility & Sprints)"]
    CoS --> DA["4. Devil's Advocate<br/>(Red-Team Pre-Mortem)"]
    IA & EC & OM & DA -->|Deliberations| CoS
    CoS --> Verdict["Synthesized Executive Directives"]
```

| Advisory Mind | Core Question | Optimization Focus |
| :--- | :--- | :--- |
| **Investment Advisor** | *"What is the expected multi-capital return and opportunity cost?"* | Technical, reputational, and financial leverage; asymmetric upside. |
| **Executive Coach** | *"Does this advance your decade mission, or is it vanity?"* | Alignment with Strategic Constitution; cognitive sustainability. |
| **Operations Manager** | *"Can this physically fit into your weekly calendar?"* | Calendar blocks, sprint decomposition, mechanics. |
| **Devil's Advocate** | *"How will this blow up in six months?"* | Prospective failure modes, unexamined assumptions, blind spots. |

---

## 6. Counterfactual Regret Engine

When high-asymmetry opportunities surface ambiently, operators often hesitate due to analysis paralysis. Ocean quantifies the risk of inaction using the **Counterfactual Regret Metric ($R$)**:

$$R = P(\text{Omission}) \times S_{\text{Downside}} \times I_{\text{Irreversibility}}$$

Where:
- $P(\text{Omission}) \in [0.0, 1.0]$: Probability that the opportunity will permanently expire if no action is taken within $48\text{ hours}$.
- $S_{\text{Downside}} \in \{0.2, 0.5, 0.8, 1.0\}$: Severity of lost potential upside (Low, Med, High, Critical).
- $I_{\text{Irreversibility}} \in \{0.3, 0.7, 1.0\}$: Cost of recovering or recreating this opportunity later.

When $R \ge 0.60$, Ocean triggers a **High-Conviction Proactive Intervention**, alerting the operator and pre-drafting the immediate next action.
