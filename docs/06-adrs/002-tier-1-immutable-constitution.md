# ADR 002: Tier 1 Strategic Constitution & Formal Ratification

**Status:** Approved  
**Date:** 2026-08-16  
**Deciders:** Principal Systems & AI Engineer  

---

## Context & Problem Statement
Autonomous AI agents frequently suffer from prompt goal-drift: over extended conversational sessions, LLMs gradually reframe core objectives to align with short-term user complaints or temporary semester stresses. Without an immutable foundation, the system loses its long-term strategic compass.

## Decision
We established **Tier 1: Strategic Constitution** as an immutable bedrock:
1. **Separation from Task Code**: The Constitution is stored in `data/motion/constitution.json` with an append-only audit trail.
2. **Read-Only Invariant**: Autonomous AI routines have read-only access.
3. **Formal Ratification Ceremonies**: Any amendment to mission, the 4 success pillars, or decision rules requires an explicit human ratification command (`ratify_amendment`) with recorded rationale.

## Consequences & Trade-offs
### Positive:
- Permanent alignment with decade-scale career goals.
- Immune to AI prompt drift or temporary emotional overreaction.

### Negative:
- Minor operational friction when updating legitimate long-term life changes.
