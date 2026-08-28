# Strategic Roadmap (v5.x → v6.0)

The long-term development roadmap for the Ocean Decision and Opportunity Operating System.

---

## 1. Evolution Milestones Overview

```mermaid
graph LR
    v50["v5.0: Architectural Maturity<br/>(Current)"] --> v51["v5.1: Multimodal Voice Ingress"]
    v51 --> v52["v5.2: Calendar & Biometric Ingestion"]
    v52 --> v53["v5.3: Bayesian Calibration Analytics"]
    v53 --> v60["v6.0: Distributed Local Multi-Agent OS"]
```

---

## 2. Milestone Breakdown

### Ocean v5.1: Multimodal Ambient Voice Ingress
- **Objective**: Zero-friction conversational voice notes on WhatsApp.
- **Capabilities**:
  - Direct processing of `.ogg` / `.m4a` WhatsApp audio files via Gemini Audio API.
  - Streaming intent classification and ambient triage directly from voice stream.
  - Conversational audio summaries for morning briefings.

### Ocean v5.2: Calendar & Biometric Ingestion
- **Objective**: Grounding the World Model in actual calendar time and biological recovery.
- **Capabilities**:
  - Automated Google Calendar integration to detect schedule fragmentation and automatically update Opportunity CRM `last_touchpoint` dates.
  - Webhook integration for Oura / Apple Health sleep metrics to dynamically adjust daily cognitive capacity limits.

### Ocean v5.3: Bayesian Calibration & Predictive Analytics
- **Objective**: Quantitative mathematical scoring of human intuition.
- **Capabilities**:
  - Longitudinal Brier score tracking across Decision Journal predictions.
  - Visualizing calibration curves (stated confidence vs. empirical outcome rate).
  - Algorithmic debiasing: automatically adjusting the model's confidence multiplier if the operator is systematically over-optimistic on specific project types.

### Ocean v6.0: Distributed Local Multi-Agent OS
- **Objective**: Complete edge sovereignty and offline resilience.
- **Capabilities**:
  - On-device local LLM execution (via local quantized models) for fast-path triage and confidential decision journaling.
  - Peer-to-peer encrypted SQLite database synchronization across workstation, server, and mobile nodes.
