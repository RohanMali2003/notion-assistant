# ADR 006: Two-Stage Intent Classification with 0ms Regex Fast-Paths

**Status:** Approved  
**Date:** 2026-08-24  
**Deciders:** Principal Systems & AI Engineer  

---

## Context & Problem Statement
Providing a single LLM with 20+ different function-calling tool schemas creates parameter confusion, schema hallucinations, high token overhead, and sluggish response times for trivial commands.

## Decision
We implemented a **Tiered Classification and Execution Pipeline**:
1. **0ms Fast-Paths**: Deterministic regex matchers intercept high-frequency keywords (`today`, `undo`, `capital`, `agenda`, `portfolio`) and resolve in $<5\text{ms}$ with zero LLM invocations.
2. **Stage 1 (Module Classifier)**: A lightweight Gemini call classifies input into one of 15 canonical modules (~350 tokens).
3. **Stage 2 (Schema Parser)**: A specialized schema prompt extracts the typed Pydantic model (`TaskAnalysis`, `FinanceActionAnalysis`, etc.) with strict enum validation.

## Consequences & Trade-offs
### Positive:
- Zero latency for everyday fast-path commands.
- Robust schema validation with automated recovery retries.
- Modular, testable handler boundaries.

### Negative:
- Natural language messages require two sequential LLM calls (totaling ~1000ms), which is offset by extreme accuracy.
