# ADR 003: Notion as View Layer and Local SQLite as Source of Truth

**Status:** Approved  
**Date:** 2026-08-18  
**Deciders:** Principal Systems Architect  

---

## Context & Problem Statement
Notion provides beautiful visual dashboards (Kanban, tables, galleries), but has significant limitations as a transactional database: strict rate limits ($3\text{ req/s}$), lack of ACID transaction support, latency ($300\text{ms}–800\text{ms}$ per round-trip), and no support for complex SQL joins or recursive CTEs.

## Decision
We established a **Dual-Storage Separation**:
1. **Authoritative Master (SQLite)**: High-integrity state (Double-entry finances, Knowledge Graph, Opportunity CRM, Decision Journal) is stored in local SQLite databases with WAL mode.
2. **Visual View Layer (Notion)**: Notion acts as a client-facing view. Ocean asynchronously pushes reconciled transaction mirrors, syllabus cards, and task overviews to Notion.
3. **Tasks Exception**: Notion remains the primary store for individual task cards, but is cached locally in SQLite to ensure fast search.

## Consequences & Trade-offs
### Positive:
- Sub-millisecond ACID transactions for financial and strategic state.
- Zero risk of Notion rate limits blocking internal reasoning or event buses.
- Rich, customizable UI dashboards preserved for the user in Notion.

### Negative:
- Requires maintaining one-way async synchronization routines between SQLite and Notion.
