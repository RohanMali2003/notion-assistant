# Reasoning Engine

The Ocean Reasoning Engine provides structured, multi-agent dialectical deliberation for strategic dilemmas, trade-offs, and commitments.

---

## 1. Purpose & The Multi-Mind Dialectic

Monolithic LLM prompts exhibit a strong consensus bias: when asked *"Should I do X?"*, a single prompt will almost always find reasons to support the user's enthusiasm.

To provide rigorous, unvarnished executive counsel, Ocean breaks reasoning into **four distinct adversarial advisory personas**, synthesized by a central **Chief of Staff**:

```mermaid
graph TD
    User["Operator Strategic Dilemma"] --> CoS["Chief of Staff Orchestrator<br/>(app/executive/chief_of_staff.py)"]
    
    CoS --> IA["1. Investment Advisor<br/>(Capital ROI & Opportunity Cost)"]
    CoS --> EC["2. Executive Coach<br/>(Socratic Query & Sustainability)"]
    CoS --> OM["3. Operations Manager<br/>(Feasibility & Mechanics)"]
    CoS --> DA["4. Devil's Advocate<br/>(Red-Team Pre-Mortem)"]
    
    IA -->|Capital Delta & Trade-Offs| Synth["Council Synthesis Engine"]
    EC -->|Constitutional Alignment & Fatigue| Synth
    OM -->|Calendar Blocks & Milestones| Synth
    DA -->|Failure Modes & Blind Spots| Synth
    
    Synth --> CoS
    CoS --> Output["Unified Executive Directives & Decision Journal Form"]
```

---

## 2. The 4 Advisory Roles

### 1. Investment Advisor (`investment_advisor.py`)
- **Mental Model**: Venture Capitalist and Capital Allocator.
- **Responsibility**: Treats time, energy, and attention as scarce investment capital. Computes expected returns across the 7-Capital Vector and quantifies explicit opportunity costs.
- **Core Question**: *"What is the expected multi-capital ROI, and what high-leverage initiative is being starved to pay for this?"*

### 2. Executive Coach (`coach.py`)
- **Mental Model**: Elite Socratic Mentor and Accountability Partner.
- **Responsibility**: Surfaces underlying emotional intent, tests alignment against the Strategic Constitution, and audits cognitive stamina.
- **Core Question**: *"Does this decision advance your decade-scale mission, or is it an ego-driven distraction?"*

### 3. Operations Manager (`operations_manager.py`)
- **Mental Model**: Chief Operating Officer and Master Scheduler.
- **Responsibility**: Assesses physical schedule feasibility, decomposes directives into 4-hour focus blocks, and tracks Notion sprint integration.
- **Core Question**: *"How will this physically fit into next week's calendar without blowing up academic deadlines?"*

### 4. Devil's Advocate (`devils_advocate.py`)
- **Mental Model**: Red-Team Adversary and Risk Auditor.
- **Responsibility**: Identifies unstated assumptions, runs 6-month prospective pre-mortems, and surfaces catastrophic downside risks.
- **Core Question**: *"Imagine this failed completely in six months. Exactly what went wrong?"*

---

## 3. Deliberation Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Operator
    participant Router as Ingress Router
    participant CoS as Chief of Staff
    participant Minds as Advisory Minds (IA, EC, OM, DA)
    participant Council as Council Formatter

    Operator->>Router: "council Should I accept the 20h/wk RA in Distributed Systems?"
    Router->>CoS: deliberate_council(dilemma_text)
    CoS->>Minds: Disperse Prompt to 4 Advisory Minds in Parallel
    Minds-->>CoS: Return Individual Dialectical Reports
    CoS->>Council: Format Unified Deliberation Matrix
    Council-->>Operator: Return Strategic Verdict + Actionable Directives
```

---

## 4. Multi-Capital Return Matrix Calculation

When evaluating initiatives, the Investment Advisor computes the projected capital delta vector:

$$\Delta \mathbf{C} = [\Delta\text{Tech}, \Delta\text{Fin}, \Delta\text{Soc}, \Delta\text{Rep}, \Delta\text{Know}, \Delta\text{Exec}, \Delta\text{Health}]$$

```
Capital Return Matrix:
• Technical:     +40 (Distributed consensus, memory profiling)
• Reputational:  +35 (Co-authorship with elite faculty)
• Financial:     +15 (Monthly graduate research stipend)
• Health:        -15 (Increased weekly cognitive load)
• Execution:     +20 (Production systems artifact)
Net Strategic Vector: +95 (Strong Positive Asymmetry)
```

---

## 5. Berkshire Hathaway Response Synthesizer

In daily operations, Ocean avoids conversational spam. The Executive Runtime's response synthesizer follows the **Berkshire Hathaway Principle**: communicate with extreme proportionality to the importance of the event:

1. **High-Conviction Urgent Alert**: Intercepts the user with formatted lead-domino actions only when an asymmetric opportunity or severe risk is detected ($R \ge 0.60$).
2. **Opportunity CRM Ingestion**: Displays contact upside, affiliation, and recommended next move.
3. **Decision Journal Recording**: Confirms prediction, assumptions, and review date.
4. **Routine Execution Fallback**: Brief, single-line confirmation (e.g., *"✅ Recorded $45.00 at Stop & Shop"* or *"✅ Task active: Read Mesh paper"*).
