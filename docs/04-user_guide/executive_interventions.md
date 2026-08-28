# User Guide: Executive Interventions

Ocean treats the operator's attention as sacred. It will never send trivial notifications, motivational quotes, or nagging reminders.

Ocean only interrupts when an **Executive Intervention** threshold is crossed.

---

## 1. Threshold Criteria for Intervention

An intervention is triggered only when the **Counterfactual Regret Score ($R$)** or the **Fatigue Risk Score** crosses critical thresholds:

$$R = P(\text{Omission}) \times S_{\text{Downside}} \times I_{\text{Irreversibility}} \ge 0.60$$

```mermaid
graph TD
    Trigger["Ingested Event / Cron Audit"] --> CheckRegret{"Regret Score R >= 0.60?"}
    CheckRegret -->|Yes| Int1["🚨 1. Asymmetric Opportunity Intervention"]
    CheckRegret -->|No| CheckDrift{"Drift Variance > 25%?"}
    
    CheckDrift -->|Yes| Int2["⚠️ 2. Strategic Drift Intervention"]
    CheckDrift -->|No| CheckFatigue{"Fatigue Score >= 70%?"}
    
    CheckFatigue -->|Yes| Int3["🔋 3. Cognitive Fatigue Intervention"]
    CheckFatigue -->|No| Quiet["Remain Silent (Zero Interruption)"]
```

---

## 2. The 3 Types of Executive Interventions

### Type 1: Asymmetric Opportunity Alert
Triggered when a high-value contact or fellowship risks expiring due to inactivity.
```
🚨 High-Conviction Strategic Alert

Opportunity: Prof. Emery Berger (UMass CICS)
Upside: Systems Lab RA / Rec Letter
Risk: Contact has been idle for 45 days (Expiring status).

🎯 Lead Domino Action:
"Hi Professor Berger, I finished reading the Mesh paper and wrote up a 3-bullet analysis on page compaction. Would love to share it over a quick 10-minute check-in this week."

Reply 'send' to confirm, or 'snooze 7d'.
```

### Type 2: Strategic Drift Warning
Triggered when real-world effort severely diverges from the Strategic Agenda.
```
⚠️ Strategic Drift Intervention

Alignment Index: 58% (CRITICAL DRIFT)
Issue: Coursework absorbed 78% of your effort this week. Systems Portfolio has had 0 hours logged in 6 days.

🎯 Proposed Trajectory Calibration:
1. Defer non-graded reading assignments for CS 677.
2. Block 9:00 AM - 1:00 PM tomorrow exclusively for Raft implementation.
```

### Type 3: Cognitive Fatigue & Burnout Alert
Triggered when high-intensity load redlines for $\ge 5$ consecutive days.
```
🔋 Cognitive Stamina Intervention

Fatigue Risk Score: 76% (HIGH)
Pattern: 5 consecutive days averaging 8.6 hours with late-night sessions.

🎯 Recommendation:
Cancel tonight's LeetCode practice. Take a complete 3-hour offline decompression buffer to protect tomorrow's research velocity.
```

---

## 3. Human Agency & Response Controls

You retain absolute authority over all interventions. You can respond with:
- **`accept` / `yes`**: Executes the pre-drafted directive or schedules the recommended block.
- **`snooze [duration]`** (e.g., `snooze 3d`): Suppresses the alert for the specified duration.
- **`dismiss`**: Archives the alert without action.
