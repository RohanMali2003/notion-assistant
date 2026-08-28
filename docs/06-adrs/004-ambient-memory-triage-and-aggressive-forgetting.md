# ADR 004: Ambient Memory Triage and Aggressive Forgetting

**Status:** Approved  
**Date:** 2026-08-20  
**Deciders:** Principal Systems & AI Engineer  

---

## Context & Problem Statement
Unbounded vector memory accumulation creates prompt bloat, dilutes model attention, and introduces contradictory retrieval over multi-month horizons.

## Decision
We implemented a **Strict 4-Tier Memory Triage Policy**:
1. **`DISCARD`**: Ephemeral noise, filler, and acknowledgments are completely dropped (0 bytes stored).
2. **`WORKING_MEMORY`**: Short-term conversational context is saved to `reality_events` with an automatic **14-day rolling TTL purge**.
3. **`WORLD_MODEL`**: Only verified state changes (people, balances, assets, decisions) are permanently stored in structured relational SQLite tables.
4. **`CONSTITUTION`**: Enduring principles stored in versioned JSON.

## Consequences & Trade-offs
### Positive:
- Prompt token efficiency maintained permanently; zero attention degradation over months.
- Clean separation between conversational banter and real-world facts.

### Negative:
- Casual conversational context older than 14 days is forgotten unless explicitly saved to the World Model.
