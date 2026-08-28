# ADR 005: Executive Staff Multi-Mind Deliberation Architecture

**Status:** Approved  
**Date:** 2026-08-22  
**Deciders:** Principal Systems & AI Engineer  

---

## Context & Problem Statement
A single general-purpose AI prompt asked for advice tends to be agreeable, superficial, and blind to second-order consequences. It lacks the adversarial tension necessary to stress-test high-stakes decisions.

## Decision
We replaced monolithic advice prompts with a **Four-Mind Dialectical Executive Council** orchestrated by a Chief of Staff:
1. **Investment Advisor**: Quantifies multi-capital ROI ($\Delta \mathbf{C}$) and opportunity costs.
2. **Executive Coach**: Probes emotional intent, sustainability, and constitutional alignment.
3. **Operations Manager**: Audits physical schedule feasibility and decomposes sprints.
4. **Devil's Advocate**: Runs red-team 6-month prospective pre-mortems.
5. **Chief of Staff**: Synthesizes the debate into unified executive directives and Decision Journal forms.

## Consequences & Trade-offs
### Positive:
- Unvarnished, multi-dimensional analysis that exposes hidden risks before commitments are made.
- Direct grounding in 7-dimensional capital accounting.

### Negative:
- Council queries require parallel model calls, resulting in slightly higher inference latency (~1.5–2.0s) for strategic dilemma queries.
