# Capability: Cognitive Energy & Momentum Engine

The Cognitive Energy & Momentum Engine monitors execution dynamics, quantifies cognitive fatigue, detects context-switching thrash, and safeguards biological stamina.

---

## 1. Purpose

Burnout is not caused by hard work; it is caused by sustained, unbuffered overwork combined with high-frequency context switching. When an operator switches between three different academic courses, research code, job applications, and financial admin in a single day, cognitive thrash spikes, focus collapses, and execution quality degrades.

Ocean's Cognitive Energy Engine acts as a **biological governor**, monitoring activity timestamps and effort fragmentation to enforce recovery buffers before cognitive exhaustion sets in.

---

## 2. Philosophy

- **Optimizes For**:
  - Deep single-domain focus sessions (high Flow vs. Thrash ratio).
  - Sustainable multi-month compounding velocity.
  - Early detection of consecutive high-intensity overwork sprints.
- **Intentionally Does NOT Optimize For**:
  - Squeezing the maximum number of working hours out of every single day.
  - Invasive biometric medical diagnosis.

---

## 3. Responsibilities

### In-Scope
- Analyzing session timestamps and daily distribution of logged hours.
- Computing the `FatigueRiskScore` ($0–100\%$) and `BurnoutRiskLevel` (`LOW`, `ELEVATED`, `HIGH`, `CRITICAL`).
- Calculating the `FlowVsThrashRatio` (deep single-domain sessions vs. fragmented multi-domain context hops).
- Detecting multi-domain thrash ($\ge 3$ unrelated domain tags within a single work window).
- Suggesting deliberate decompression buffers during weekly planning.

### Out-of-Scope
- Acting as a medical device or health diagnostic tool.

---

## 4. Mental Model

Think of this subsystem as a **Cognitive Tachometer and Pit-Crew Chief**. It watches your engine RPM. If you redline for 6 consecutive days or thrash gears across multiple domains, it waves the caution flag and orders a pit stop before the engine blows.

```
┌─────────────────────────────────────────────────────────────┐
│                 Cognitive Tachometer Gauges                 │
├──────────────────────────────┬──────────────────────────────┤
│ Fatigue Risk: 74% (HIGH)     │ Flow/Thrash Ratio: 1.8 (POOR)│
│ Consecutive Sprint Days: 6   │ Burnout Risk: ELEVATED       │
└──────────────────────────────┴──────────────────────────────┘
```

---

## 5. User Experience

- **Inspect Energy**: `"energy"` or `"fatigue"` (0ms fast-path)
  ```
  🔋 Cognitive Energy & Sustainability:
  • Fatigue Risk Score: 68% (ELEVATED)
  • Flow vs. Thrash Ratio: 3.4 (Moderate focus)
  • Consecutive High-Intensity Days: 5 (Avg 8.4h/day)
  • Context Switching: 2 domains today (Systems, Coursework)

  ⚠️ Sustainability Warning: You have sustained >8h/day for 5 consecutive days.
  🎯 Recommendation: Schedule a 4-hour decompression buffer on Sunday afternoon."
  ```
- **Context-Switching Alert**:
  ```
  Ocean: "⚠️ Attention Alert: Your effort today is fragmented across 4 unrelated domains (#UMass Admin, #Finances, #Leetcode, #Research). Focus on your lead domino to protect momentum."
  ```

---

## 6. Internal Flow

```mermaid
graph TD
    Events["Logged Activity Feed & Timestamps"] --> Engine["Cognitive Energy Monitor (app/motion/energy_monitor.py)"]
    
    Engine --> CalcHours["Calculate Daily Duration & Consecutive High-Load Days"]
    Engine --> CalcThrash["Compute Flow vs. Thrash Ratio (Domain Transitions)"]
    Engine --> Score["Calculate FatigueRiskScore (0–100%)"]
    
    Score --> ThresholdCheck{"FatigueRiskScore >= 70% OR Consecutive Days >= 6?"}
    ThresholdCheck -->|Yes| Alert["Flag Elevated / High Burnout Risk"]
    ThresholdCheck -->|No| Green["Maintain Sustainable Velocity"]
    
    Alert --> Intervene["Inject Recovery Buffer into Weekly Plan"]
```

---

## 7. Subsystem Relationships

- **Event Bus**: Ingests task, study, and code-review events with precise timestamps.
- **Executive Staff (Coach)**: The Executive Coach references the `FatigueRiskScore` during Sunday reviews to prevent overcommitment.
- **Strategic Agenda**: Ensures that fatigue warnings prompt the operator to protect the top priority while shedding lower-tier tasks.

---

## 8. Data Model & Metrics

```python
class BurnoutRiskLevel(str, Enum):
    LOW = "LOW"
    ELEVATED = "ELEVATED"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class CognitiveEnergyMetrics(BaseModel):
    fatigue_risk_score: float = Field(..., description="0-100% fatigue index")
    flow_vs_thrash_ratio: float = Field(..., description="Focus sessions / context hops")
    consecutive_sprint_days: int = Field(..., description="Consecutive days >= 8h")
    burnout_risk_level: BurnoutRiskLevel = Field(default=BurnoutRiskLevel.LOW)
    recommended_recovery_hours: float = Field(default=0.0)
```

---

## 9. Examples

### Good Example (Proactive Recovery Injection)
```
User: "Plan my schedule for tomorrow: 4h Raft, 3h CS 677, 2h LeetCode, 2h Substack"
Ocean: "⚠️ Capacity Advisory: Total requested time (11h) exceeds your 7-day sustainable threshold (Current Fatigue: 72%).
🎯 Recommended Adjusted Plan (8.5h):
• 4h Raft Leader Election [Lead Domino — Agenda #2]
• 3h CS 677 Lab 2 Benchmark
• 1.5h Decompression Buffer (Walk / Exercise)
(Defer Substack and LeetCode to Wednesday to preserve cognitive stamina)"
```

---

## 10. Tradeoffs

- **Timestamp Heuristics vs. Biometric Wearables**: Ocean relies on activity timestamps and task durations rather than requiring biometric rings or watches. This provides 80% of the value with zero hardware dependencies.

---

## 11. Future Evolution

- **Wearable Health Integration**: Optional webhook ingestion for Oura / Apple Health sleep scores to dynamically scale daily capacity limits based on biological recovery.
