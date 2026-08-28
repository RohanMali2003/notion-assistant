# Capability: Decision Journal

The Decision Journal is a structured, closed-loop instrument designed to compound human judgment, calibrate predictive intuition, and eliminate hindsight bias over multi-month horizons.

---

## 1. Purpose

Human beings are notoriously poor at evaluating the quality of their own past decisions. When an outcome is favorable, people attribute it to skill; when unfavorable, to bad luck. Crucially, without a contemporaneous record of what was known and predicted at the time of the decision, hindsight bias alters memories to fit whatever occurred.

The Ocean Decision Journal eliminates this distortion by forcing the operator to record **explicit, falsifiable predictions, underlying assumptions, and rejected alternatives** at the moment a commitment is made, followed by a mandatory post-mortem audit 6 months later.

---

## 2. Philosophy

- **Optimizes For**:
  - Closed-loop prediction calibration (comparing forecasts against physical reality).
  - Explicit assumption extraction and pre-mortem risk identification.
  - Recording rejected alternatives to preserve decision context.
- **Intentionally Does NOT Optimize For**:
  - Daily personal journaling, emotional venting, or unstructured diary logs.
  - Recording low-stakes tactical choices (e.g., what to eat for lunch).

---

## 3. Responsibilities

### In-Scope
- Managing the `decision_journal` table in `data/ocean.db`.
- Extracting decisions, rationales, rejected alternatives, assumptions, predictions, and confidence levels from user interactions.
- Scheduling and triggering 6-month calibration review milestones.
- Storing post-mortem outcomes and computing historical calibration accuracy.

### Out-of-Scope
- Autonomously making decisions on the operator's behalf.

---

## 4. Mental Model

Think of the Decision Journal as a **Scientific Laboratory Notebook for High-Stakes Career Bets**. You record your hypothesis, set a date for the experiment to conclude, and measure the accuracy of your model when physical reality arrives.

---

## 5. User Experience

### 1. Recording a Decision
```
User: "I decided to turn down the consulting offer and spend that time building Ocean and Raft."
Ocean: "📖 Decision Journaled: Reject Consulting / Focus on Systems
- Strategic Agenda: #2 Build Systems Flagship Artifacts
- Rationale: High-leverage portfolio artifact compounds more than short-term consulting income.
- Alternatives Rejected: Accept 10h/wk consulting ($75/hr).
- Assumptions: Monthly runway remains sufficient; Raft milestone can be built in 8 weeks.
- Prediction (Review in 6mo): Raft implementation and benchmark suite completed by Feb 2027.
- Confidence: HIGH (90%)
(Calibration review scheduled for Feb 28, 2027)"
```

### 2. The 6-Month Calibration Review
```
Ocean: "📅 Decision Calibration Due: 'Reject Consulting / Focus on Systems' (Aug 28, 2026)
• Stated Prediction: Raft benchmark suite completed by Feb 2027.
• Stated Assumptions: Runway sufficient; Raft built in 8 weeks.

❓ Post-Mortem Audit: What was the actual physical outcome?"
```

---

## 6. Internal Flow

```mermaid
graph TD
    User["Operator Decision Statement"] --> Parse["Extract DecisionJournalEntry"]
    Parse --> DB["Insert into decision_journal (data/ocean.db)"]
    DB --> Sched["Schedule Review Milestone (TODAY + 180 Days)"]
    
    Sched --> Latency["6 Months Physical Reality Execution"]
    
    Latency --> Trigger{"Review Date Reached?"}
    Trigger -->|Yes| Prompt["Prompt Operator for Post-Mortem Outcome"]
    Prompt --> Outcome["Record Actual Outcome & Update Status -> REVIEWED"]
    Outcome --> Calib["Update Calibration Accuracy Score"]
```

---

## 7. Subsystem Relationships

- **Executive Council**: Major dilemma deliberations automatically format output into a Decision Journal proposal.
- **Strategic Agenda**: Decisions are indexed by the Strategic Agenda item they serve.
- **Sunday Executive Review**: Proactively flags pending calibration reviews.

---

## 8. Data Model (`decision_journal`)

```mermaid
classDiagram
    class DecisionJournalEntry {
        +String id PK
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
        +Status status
    }
    class Confidence {
        <<enumeration>>
        HIGH
        MEDIUM
        LOW
    }
    class Status {
        <<enumeration>>
        PENDING_REVIEW
        REVIEWED
        CANCELLED
    }
    DecisionJournalEntry --> Confidence
    DecisionJournalEntry --> Status
```

---

## 9. Examples

### Good Example (Closing the Calibration Loop)
```
User: "The Raft implementation was completed, but benchmarking took 3 weeks longer than expected due to network simulation issues."
Ocean: "✅ Post-Mortem Recorded. Status: REVIEWED.
- Outcome: Validated with timeline variance (+3 weeks).
- Lesson: Add a 30% time buffer for distributed systems test harnesses."
```

---

## 10. Tradeoffs

- **Mandatory Prediction Rigor vs. Friction**: Forcing the operator to formulate a testable prediction takes 30 seconds of cognitive effort, but is the sole reason why intuition can be calibrated over time.

---

## 11. Future Evolution

- **Brier Calibration Dashboards**: Visualizing historical calibration curves (e.g., plotting stated confidence vs. actual historical outcome frequency).
