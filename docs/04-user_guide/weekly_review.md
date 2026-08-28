# User Guide: Weekly Executive Review

The Sunday Executive Review is the primary governance ritual of Ocean, designed to calibrate strategic trajectory, audit capital velocity, and prevent allocation drift.

---

## 1. The Sunday Review Ritual (18:00 PM)

Every Sunday evening, Ocean compiles all ingested events, completed tasks, financial outlays, and relationship touchpoints into an **Autonomous Executive Briefing**.

```mermaid
graph TD
    Trigger["Sunday 18:00 (cron/weekly_digest.py)"] --> Briefing["1. Ingest Executive Briefing"]
    Briefing --> Qs["2. Answer 6 Core Reflection Questions"]
    Qs --> Audit["3. Audit 7-Capital Vector & Portfolio Drift"]
    Audit --> CRM["4. Review Opportunity CRM Expiring Contacts"]
    CRM --> Calib["5. Execute Pending Decision Post-Mortems"]
    Calib --> Plan["6. Ratify Next Week's Lead Dominos"]
```

---

## 2. The 6 Core Reflection Questions

Grounded in the [Tier 1 Strategic Constitution](file:///c:/Users/rohan/Projects/notion-assistant/docs/00-introduction/principles.md), evaluate your past 7 days against these 6 non-negotiable questions:

1. **What increased my market value this week?**
   *(Did you build a production-grade artifact, learn a hard systems concept, or write a technical paper?)*
2. **What increased my reputation this week?**
   *(Did you deliver high-quality work to a professor, mentor, or engineering team?)*
3. **What created new opportunities?**
   *(Did you reach out to an elite contact, attend a high-signal workshop, or publish an artifact?)*
4. **What work produced the highest leverage?**
   *(Which 20% of your time produced 80% of your progress toward Agenda #1?)*
5. **What work should never be repeated because the return was too low?**
   *(Which compliance or administrative tasks consumed too much time for negligible payoff?)*
6. **If this week repeated fifty times, where would I end up?**
   *(Are you on an exponential compounding trajectory or a flat linear treadmill?)*

---

## 3. Auditing Portfolio Drift & Capital Velocity

Ocean presents your weekly allocation vector:

```
📊 Weekly Strategic Portfolio Audit:
• Strategic Alignment Index: 78% (Healthy Alignment)
• Systems Portfolio:   34h logged (42% vs 40% target) [Compounding]
• Coursework Mastery:  22h logged (28% vs 25% target) [Stable]
• Research Lab RA:     14h logged (18% vs 20% target) [Stable]
• Health & Stamina:    6h logged  (8% vs 10% target)  [Attention Needed]
• Network & Outbound:  4h logged  (5% vs 5% target)   [Compounding]

Capital Velocity (ΔC):
[+35 Technical, +15 Reputational, +10 Financial, +5 Network, -5 Health]
```

---

## 4. Opportunity CRM & Decision Calibration Review

During the review, Ocean surfaces:
1. **Expiring Contacts**: Any CRM entity without a touchpoint in $>45\text{ days}$ (e.g., *"Dr. Alex Thorne has been idle for 48 days. Recommended move: Send benchmark update"*).
2. **Decision Calibration Post-Mortems**: Any Decision Journal entry that has reached its 6-month review date.

---

## 5. Ratifying Next Week's Lead Dominos

Conclude the review by locking in the top 3 Lead Dominos for the upcoming week:
```
User: "Lead dominos for next week: 1) Raft RPC harness, 2) CS 677 Benchmark write-up, 3) Email Prof. Berger"
Ocean: "🔒 Week Locked: 3 Lead Dominos registered in Strategic Agenda #1 & #2.
Executive Staff standing by."
```
