# User Journeys

Ocean is designed to support the operator across multiple nested temporal horizons: from sub-second tactical interactions to multi-year strategic calibration loops.

```mermaid
graph LR
    subgraph Daily["Daily Cadence"]
        J1["Morning Briefing"] --> J2["Ambient Real-Time Capture"]
        J2 --> J3["Evening Sweep"]
    end

    subgraph Weekly["Weekly Cadence"]
        J3 --> J4["Sunday Executive Review"]
        J4 --> J5["Portfolio Rebalancing"]
    end

    subgraph Strategic["Multi-Month Cadence"]
        J5 --> J6["High-Stakes Decision Council"]
        J6 --> J7["6-Month Post-Mortem Calibration"]
    end
```

---

## 1. Journey 1: The Tactical Morning Dispatch

### Purpose
To orient the operator within 30 seconds, surface the single highest-leverage lead domino for the day, and protect focus before reactive inbound communications take over.

### Flow
1. **07:30 AM Trigger**: Automated cron job (`cron/check_reminders.py`) executes or user texts `"today"` (0ms fast-path).
2. **Context Assembly**: Ocean pulls high-priority tasks from Notion, evaluates pending deadlines, and checks active critical path milestones.
3. **Dispatch Delivery**:
   ```
   🌅 Morning Briefing — Friday, Aug 28

   🎯 Lead Domino (Strategic Agenda #1):
   • Complete Raft leader election test harness #Systems [High] (Due Today)

   📋 Secondary Execution:
   • CS 677 Lab 2 benchmark analysis #Schoolwork [Med] (Due Sat)
   • Follow up with Prof. Berger regarding Mesh profiler #Research [Med]

   💰 Runway: 142 days ($0 cash depletion: Jan 17, 2027)
   🔋 Fatigue Risk: LOW (Flow/Thrash: 4.2)
   ```

---

## 2. Journey 2: Ambient Real-Time Evidence Capture

### Purpose
To capture real-world state changes (expenses, split bills, meeting notes, code commits, receipts) with zero cognitive friction during active sprints.

### Scenario A: Conversational Split Expense
```
Operator: "dinner was $90 with Rehan and Alex at Amherst Cinema, I paid with Discover"
Ocean: "✅ Recorded $90.00 at Amherst Cinema (☕ Food & Dining).
- Discover it Credit Card: -$90.00
- Rehan Receivable: +$30.00
- Alex Receivable: +$30.00
- Your Net Share: $30.00
(Posted balanced journal transaction #txn_8f3a9d)"
```

### Scenario B: Multimodal Receipt Scanning
```
Operator: [Sends photo of grocery receipt from Stop & Shop]
Ocean: "📸 Receipt Processed: Stop & Shop ($45.62)
- Extracted 6 line items (Milk, Eggs, Spinach, Chicken, Rice, Oats)
- Category: 🥗 Groceries & Essentials
- Account: Chase Checking
- Perceptual Hash: dHash_9f8c2b (No duplicate detected)
✅ Posted transaction. Remaining Groceries budget: $214.38."
```

### Scenario C: GitHub LeetHub Code Review Ingress
1. Operator pushes a solution to their LeetCode GitHub repository.
2. Webhook triggers `app/leetcode_service.py`.
3. Ocean fetches problem metadata from LeetCode GraphQL, matches against NeetCode 150, analyzes time/space complexity, and sends a WhatsApp feedback digest with a follow-up challenge question.

---

## 3. Journey 3: The High-Stakes Decision Council

### Purpose
To red-team a major dilemma, quantify opportunity costs, surface unexamined assumptions, and journal an explicit testable prediction.

```mermaid
sequenceDiagram
    autonumber
    actor User as Operator
    participant Router as Persona Router
    participant CoS as Chief of Staff
    participant Council as Advisory Minds (IA, EC, OM, DA)
    participant DB as Decision Journal (SQLite)

    User->>Router: "council Should I take on a 20h/wk RA position in Distributed Systems Lab?"
    Router->>CoS: Convene Executive Council
    CoS->>Council: Request Parallel Deliberations
    Council-->>CoS: Multi-Capital ROI, Feasibility, Pre-Mortem & Intent
    CoS-->>User: Synthesized Executive Verdict & Decision Form
    User->>Router: "Decided: Yes, accepted the RA position."
    Router->>DB: Record Decision Journal Entry (6mo review scheduled)
    DB-->>User: "📖 Decision Journaled. Calibration review set for Feb 28, 2027."
```

### Transcript:
```
Operator: "council Should I accept the 20h/wk Distributed Systems Lab RA position?"
Ocean: "🏛️ Executive Council Deliberation: Distributed Systems RA

1. 📈 Investment Advisor (Capital ROI):
- Expected Return: +40 Technical, +35 Reputational, +15 Network.
- Opportunity Cost: Requires sacrificing 10h/wk of personal Ocean development and 5h/wk of LeetCode. Net positive asymmetric return for Agenda #1.

2. 🛡️ Devil's Advocate (Pre-Mortem Failure Analysis):
- Failure Mode: Coursework load in Oct/Nov leads to academic penalty or superficial research contributions without paper authorship.
- Guardrail: Secure explicit agreement on research deliverables before Day 1.

3. 🧭 Executive Coach (Intent & Sustainability):
- Does this advance your decade horizon? Yes. Directly accelerates career optionality.
- Sustainability Risk: Consecutive 60h weeks will trigger fatigue by Week 6.

4. ⚙️ Operations Manager (Execution Mechanics):
- Feasibility: Requires blocking 4-hour uninterrupted research chunks on Tue/Thu.

⚖️ CHIEF OF STAFF VERDICT: ACCEPT (High Conviction)
Condition: Cap coursework compliance time to 15h/wk to protect research focus."
```

---

## 4. Journey 4: The Sunday Executive Review Ritual

### Purpose
To evaluate weekly velocity, audit the 7-Dimensional Capital Vector, detect allocation drift, and re-anchor the Strategic Agenda.

### Flow
1. **Sunday 18:00 Trigger**: `cron/weekly_digest.py` generates the weekly executive briefing.
2. **The 6 Core Reflection Questions**:
   - What increased my market value this week?
   - What increased my reputation this week?
   - What created new opportunities?
   - What work produced the highest leverage?
   - What work should never be repeated because the return was too low?
   - If this week repeated fifty times, where would I end up?
3. **Metrics Evaluated**:
   - Strategic Alignment Index (e.g., $78\%$ alignment).
   - Capital Vector Velocity ($\Delta \mathbf{C} = [+25\text{ Tech}, +10\text{ Rep}, +5\text{ Fin}, -5\text{ Health}]$).
   - Drift Alerts (e.g., *“Coursework absorbed 12 hours above budget; Systems Portfolio neglected for 4 days”*).

---

## 5. Journey 5: The Semi-Annual Calibration Post-Mortem

### Purpose
To close the feedback loop on human judgment by comparing historical predictions against physical reality 6 months later.

### Flow
1. **Scheduled Trigger**: Executive Runtime detects `review_date <= TODAY` for pending Decision Journal entries.
2. **Prompt to Operator**:
   ```
   📅 Decision Calibration Due: 'Accepted Distributed Systems Lab RA' (Decided: Aug 28, 2026)

   • Your Prediction: "Will complete Raft/Mesh integration and co-author a workshop submission by Feb 2027."
   • Confidence at Decision: HIGH (90%)
   • Stated Assumptions: "Professor will provide active mentorship; course load manageable."

   ❓ Post-Mortem Audit: What was the actual physical outcome?
   ```
3. **Operator Response & Calibration**:
   ```
   Operator: "Workshop paper was accepted at SOSP workshop; mentorship was strong but coursework took more time than expected."
   Ocean: "✅ Post-Mortem Recorded. Status: REVIEWED.
   - Outcome: SUCCESSFUL_VALIDATION
   - Calibration Rating: High Calibration Accuracy
   - Lesson Extracted: Research velocity exceeded baseline; time estimation for core courses was optimistic by 20%."
   ```
