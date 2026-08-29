# System Overview: Ocean Core Operating System

> **"Ocean has only one capability: helping the user make better decisions. Tools are merely ways to observe or change reality."**

Ocean is architected as an **Executive Cognitive Operating System** where conversational intelligence orchestrates working memory and persistent executive state, and modules exist as **pure atomic capability tools** that observe or mutate reality.

---

## 1. System Topology & Cognitive Pipeline

```mermaid
graph TD
    User["Incoming Request (WhatsApp / Telegram / API)"] --> FastPath["Deterministic Fast-Path Router<br/>(0ms LLM Latency: today, undo, mission, menus)"]
    
    FastPath -->|Conversational Inquiries| Core["Ocean Core Orchestrator<br/>(app/engine/ocean_core.py)"]
    
    subgraph Context["Step 1: Build Context"]
        WM["Working Memory (Ephemeral)"]
        ES["Executive State (Durable SQLite)"]
        AM["Attention Manager (Interrupt Controller)"]
        CM["Confidence Manager (World Model Calibration)"]
    end
    
    Core --> Context
    
    Context --> Reason["Step 2: Reason & Reality Diff<br/>(Modes: Operator, Analyst, Executive, Coach, Devil's Advocate)"]
    
    Reason --> Tools["Step 3: Execute Atomic Capability Tools<br/>(Tasks, Finance, Workspace, Memory, Learning, Comms)"]
    
    Tools --> Repos["Repository Layer<br/>(TaskRepository, WorkspaceRepository, FinanceRepository)"]
    Tools --> EventBus["Ocean Event Bus<br/>(Append-Only SQLite Log)"]
    
    Tools --> StateUpdate["Step 4: Update State<br/>(Update Working Memory & Executive State)"]
    StateUpdate --> Response["Step 5: Respond & Synthesize<br/>(Interactive Cards & Clear Markdown)"]
```

---

## 2. Core Subsystems

### 1. Working Memory (`app/engine/working_memory.py`)
- **Nature**: Ephemeral session state.
- **Contents**: Active entity (e.g. *"Prof. Berger"*), active in-progress draft, active workflow step, temporary assumptions.
- **Lifecycle**: Naturally decays upon conversational inactivity (TTL-based).

### 2. Executive State (`app/engine/executive_state.py`)
- **Nature**: Durable persistent reality model in SQLite table `executive_state`.
- **Contents**:
  - `mission`: Today's lead objective.
  - `current_phase`: E.g. *"Amherst Relocation & Semester 1 Kickoff"*.
  - `lead_domino`: The single high-leverage action unlocking progress.
  - `biggest_bottleneck`: Primary constraint.
  - `current_bet`: Active strategic hypothesis.
  - `greatest_risk`: Downside risk being hedged.
  - `confidence`: Trajectory confidence score (0.0 to 1.0).
  - `momentum`: Momentum indicator (`increasing`, `stable`, `stalling`).

### 3. Attention Manager & Interrupt Controller (`app/engine/attention_manager.py`)
- **Nature**: Evaluates urgency and impact scores (0 to 100) to answer: **"What deserves interruption?"**
- High-urgency deadlines and asymmetric opportunities trigger active interruption; routine tasks remain passive.

### 4. Confidence Manager (`app/engine/confidence_manager.py`)
- **Nature**: World model calibration guiding whether Ocean acts autonomously ($\ge 0.75$) or asks clarifying questions ($< 0.75$).

### 5. Atomic Capability Tools (`app/tools/`)
- Every tool obeys the strict contract:
  $$\text{Input} \longrightarrow \text{Validation} \longrightarrow \text{Mutation} \longrightarrow \text{Domain Event} \longrightarrow \text{Result}$$
- Zero prompting, zero synthesis, zero presentation formatting inside tools.

---

## 3. Autonomous Executive Loop (`app/cron/executive_loop.py`)

A background cron process periodically scans reality:
- Evaluates mission freshness and relationship decay.
- Checks if open loops or deadlines have crossed the interruption threshold.
- Generates proactive alerts when actionable.
