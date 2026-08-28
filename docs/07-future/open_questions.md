# Open Architectural & UX Questions

Unresolved design tensions and architectural trade-offs under active debate in the Ocean ecosystem.

---

## 1. Agency vs. Autonomous Execution

### The Tension
How much agency should Ocean possess without explicit human confirmation?
- **Conservative Posture**: Ocean strictly pre-drafts actions (emails, bill settlements, task reassignments) and waits for a 1-tap confirmation.
- **Autonomous Posture**: Ocean autonomously clears roommate debts when matching payments are detected and shifts low-priority tasks when deadlines lapse.

### Current Stance
Human agency is absolute. Ocean challenges and pre-drafts, but **never mutates external systems without human confirmation**.

---

## 2. The Cold-Start Calibration Problem

### The Tension
The Decision Journal's primary value proposition is closed-loop calibration. However, because calibration loops operate on 3-to-6-month horizons, a new operator receives zero feedback on their predictive accuracy during their first 90 days.

### Potential Solutions
1. **Micro-Predictions**: Introducing 7-day tactical forecasts (e.g., predicting exact weekly hours spent on coursework vs. research) to provide immediate calibration feedback while longer-term bets mature.
2. **Historical Backfill**: Allowing operators to retroactively journal major decisions from the past 12 months with known outcomes.

---

## 3. Cloud Intelligence vs. Edge Sovereignty

### The Tension
Advanced multi-mind council deliberation and multimodal vision currently require cloud LLMs (Gemini 2.5 Flash). However, financial transactions, private contact notes, and strategic journal entries represent highly sensitive personal data.

### Long-Term Resolution
A hybrid edge-cloud architecture: local quantized models (e.g. 8B parameter models) handle 100% of memory triage, CRM extraction, and local ledger queries; cloud models are invoked only for complex, sanitized council debates.
