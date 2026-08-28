# Capability: Strategic Agenda & Portfolio Allocation

The Strategic Agenda and Portfolio subsystem enforces extreme focus by maintaining a strict, five-item battle plan and auditing allocation drift across core life holdings.

---

## 1. Purpose

When everything is a priority, nothing is a priority. High-agency operators constantly face priority inflation: exciting new projects, papers, and ideas accumulate until attention is fragmented across a dozen concurrent initiatives.

The Ocean Strategic Agenda solves this by enforcing a **strict upper bound of 5 active battle priorities** for the current 6-month campaign. Any new commitment requires an explicit decision to displace an existing priority.

---

## 2. Philosophy

- **Optimizes For**:
  - Zero-sum priority discipline (maximum 5 active battle priorities).
  - Target versus actual resource allocation tracking across holdings (Ocean, Coursework, Research, Health, Network).
  - Mathematical drift detection when logged effort deviates from stated targets.
- **Intentionally Does NOT Optimize For**:
  - Managing dozens of minor backlog items.
  - Allowing unprioritized "maybe later" lists to contaminate the active campaign.

---

## 3. Responsibilities

### In-Scope
- Storing the active 5 priorities in `data/ocean.db` (`strategic_agenda`).
- Tracking portfolio holdings and comparing target vs. actual hours logged.
- Calculating the weekly **Strategic Alignment Index** ($0–100\%$).
- Enforcing human confirmation before displacing an active agenda item.

### Out-of-Scope
- Managing daily task checklists (delegated to [Tasks & Workspace](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/tasks.md)).

---

## 4. Mental Model

Think of this subsystem as your **Strategic Campaign Map and Portfolio Asset Allocation Model**. Just as a fund manager maintains target weights across asset classes, Ocean maintains target weights across your career holdings and sounds the alarm when you drift.

```
┌─────────────────────────────────────────────────────────────┐
│                 Strategic Agenda (Top 5)                    │
├─────────────────────────────────────────────────────────────┤
│ 1. Secure Elite Systems Research Position (RA / Lab)        │
│ 2. Build Ocean & Systems Portfolio Flagship Artifacts       │
│ 3. Maintain Academic Distinction & Coursework Mastery       │
│ 4. Deepen Faculty & Peer Network (CICS Leverage)            │
│ 5. Safeguard Health, Financial Runway & Visa Stability      │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. User Experience

- **Inspect Agenda**: `"agenda"` (0ms fast-path)
- **Inspect Portfolio**: `"portfolio"` (0ms fast-path)
  ```
  📊 Strategic Portfolio Holdings:
  • Ocean & Systems Portfolio:  Target 40% | Actual 45% (Compounding)
  • Coursework Mastery:         Target 25% | Actual 30% (Stable)
  • Research Lab Engagement:    Target 20% | Actual 15% (Under-allocated)
  • Health & Cognitive Stamina: Target 10% | Actual 7%  (At Risk)
  • Network & Relationships:    Target 5%  | Actual 3%  (Stable)

  ⚠️ Drift Alert: Research Lab Engagement is 5% below target.
  ```
- **Displacing a Priority**:
  ```
  User: "Add priority: Launch a paid developer newsletter"
  Ocean: "⚠️ Capacity Invariant: The Strategic Agenda already contains 5 active battle priorities.
  Adding 'Launch Developer Newsletter' requires displacing one of:
  1. Secure Systems RA
  2. Build Ocean & Systems Portfolio
  3. Coursework Mastery
  4. Deepen Faculty Network
  5. Safeguard Health & Runway

  Reply with the number of the item you wish to archive, or 'cancel'."
  ```

---

## 6. Internal Flow

```mermaid
graph TD
    LoggedEvents["Ingested Task & Study Events"] --> Portfolio["Strategic Portfolio Engine"]
    Portfolio --> Compute["Compute Actual Hours per Holding (7d Window)"]
    Compute --> Compare["Compare Actual vs. Target Allocation Vector"]
    Compare --> Score["Calculate Strategic Alignment Index (0–100%)"]
    
    Score --> DriftCheck{"Drift Variance > 15%?"}
    DriftCheck -->|Yes| Alert["Generate Strategic Drift Warning"]
    DriftCheck -->|No| Normal["Record Healthy Alignment"]
    
    Alert --> Briefing["Include in Sunday Executive Briefing"]
```

---

## 7. Subsystem Relationships

- **Tier 1 Constitution**: The Strategic Agenda operationalizes the long-term mission for the current 6-month horizon.
- **Opportunity CRM**: High-value contacts are tagged with the specific Agenda item they advance.
- **Cognitive Energy Monitor**: Monitors whether high portfolio commitments exceed sustainable biological thresholds.

---

## 8. Data Model (`strategic_agenda`)

```sql
CREATE TABLE IF NOT EXISTS strategic_agenda (
    rank INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    target_horizon_months INTEGER DEFAULT 6,
    is_active INTEGER DEFAULT 1
);
```

---

## 9. Examples

### Good Example (Drift Detection)
```
User: "portfolio"
Ocean: "📊 Strategic Portfolio Status:
• Strategic Alignment Index: 64% (ELEVATED DRIFT)
• Primary Drift Vector: Coursework absorbed 38 hours (68% of total effort), starving Systems Portfolio (4h logged, 7% vs 35% target).
🎯 Recommendation: Cap coursework compliance to 15h next week to restore portfolio momentum."
```

---

## 10. Tradeoffs

- **Strict 5-Item Constraint vs. Flexibility**: Capping priorities at 5 prevents the illusion that one can pursue ten simultaneous goals effectively.

---

## 11. Future Evolution

- **Quarterly Portfolio Rebalancing Ceremonies**: Formal conversational reviews at the end of each academic semester to retire completed campaigns and ratify the next 5 priorities.
