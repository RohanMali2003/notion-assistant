# User Guide: Daily Workflow

How to operate Ocean on a daily cadence to maintain extreme strategic focus, capture ambient state, and eliminate administrative drag.

---

## 1. The Daily Rhythm

Operating with Ocean follows a disciplined, three-part daily rhythm:

```mermaid
graph TD
    subgraph Morning["07:30 — The Morning Dispatch (30 Seconds)"]
        M1["Read Morning Briefing on WhatsApp"]
        M2["Identify the Lead Domino for the Day"]
    end

    subgraph Daytime["Daytime — Ambient Deep Work & Capture (Zero-Tax)"]
        D1["Execute Deep Focus Blocks"]
        D2["Ambient Expense & Split Logging"]
        D3["Receipt Photos & Meeting Notes"]
    end

    subgraph Evening["21:00 — The Evening Sweep (60 Seconds)"]
        E1["Check Off Completed Tasks"]
        E2["Confirm Zero Unreconciled Items"]
        E3["Shutdown & Decompress"]
    end

    Morning --> Daytime --> Evening
```

---

## 2. Morning: The Tactical Dispatch (07:30 AM)

Your day begins with a high-signal briefing delivered to your WhatsApp/Telegram:

```
🌅 Morning Briefing — Thursday, Aug 28

🎯 Lead Domino (Strategic Agenda #1):
• Complete Raft Leader Election State Machine #Systems [High] (Due Today)

📋 Supporting Execution:
• CS 677 Lab 2 Benchmark Script #Schoolwork [Med] (Due Fri)
• Email Prof. Berger with Mesh takeaway #Research [Med]

💰 Runway: 142 days ($0 cash depletion: Jan 17, 2027)
🔋 Fatigue Risk: LOW (Flow/Thrash: 4.8)
```

### Action Items:
1. Confirm the **Lead Domino**: Ensure your first 3–4 hour deep work block is allocated exclusively to this task.
2. Note any urgent secondary items.

---

## 3. Daytime: Ambient Frictionless Capture

During the day, you should never open a spreadsheet, task app, or database form. Interact ambiently over chat:

### Logging Expenses & Splits
- *"spent $14.50 at Blue Wall for lunch using Chase"*
- *"dinner was $84 with Rehan and Alex at Amherst Cinema, I paid with Discover"*
- *[Photo of supermarket receipt]* $\rightarrow$ Ocean extracts line items and posts balanced double-entry journals.

### Capturing Meeting Takeaways & Relationships
- *"Met with Dr. Alex Thorne from Google Brain; discussed MLSys paper and offered to review our benchmark numbers next week."*
  $\rightarrow$ Ocean automatically creates/updates the Opportunity CRM entry, sets status to `Active`, and logs a follow-up task.

### Fast-Path Inquiries
- `"today"` $\rightarrow$ Instant listing of today's pending tasks ($<5\text{ms}$).
- `"undo"` $\rightarrow$ Instantly rolls back the previous mutation if you made a typo.
- `"capital"` $\rightarrow$ Shows current 7-Capital Vector reserves and 7-day velocity.

---

## 4. Evening: The Daily Sweep (21:00 PM)

Before closing your laptop, perform a 60-second sweep:

1. **Mark Tasks Done**:
   - *"Mark Raft leader election done"* $\rightarrow$ Ocean updates Notion and logs technical capital.
2. **Review Tomorrow's Horizon**:
   - *"What's due tomorrow?"* $\rightarrow$ Ocean returns tomorrow's commitments so there are zero morning surprises.
3. **Shutdown**:
   - Ocean preserves state. No open tabs, unorganized notes, or floating receipts.
