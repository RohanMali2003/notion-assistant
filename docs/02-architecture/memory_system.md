# Memory System

The Ocean Memory System implements a bounded, 4-tier memory hierarchy with aggressive automatic forgetting to prevent context pollution and maximize reasoning signal.

---

## 1. Purpose & The Failure of Infinite Memory

Traditional conversational agents attempt to store infinite chat histories in vector databases. Over weeks and months, this creates fatal failure modes:
1. **Context Pollution**: The LLM context window fills with stale, irrelevant chatter (e.g., pizza toppings discussed 4 months ago), diluting attention from high-priority strategic goals.
2. **Hallucinatory Inconsistencies**: The agent retrieves contradictory statements from different stages of a project's evolution.
3. **High Latency & Cost**: Massive prompt injections inflate inference latency and token burn.

Ocean solves this by enforcing an explicit **Memory Triage Policy**: information is aggressively classified upon arrival, and ephemeral context is forgotten automatically.

```mermaid
graph TD
    Input["Incoming User Message"] --> Triage{"Ambient Triage Engine"}
    
    Triage -->|Trivial chatter / acks / filler| D["1. Ephemeral Discard<br/>(0 Bytes Stored — Dropped Instantly)"]
    Triage -->|Short-term sprint context| WM["2. Working Memory<br/>(SQLite — 14-Day Rolling TTL Purge)"]
    Triage -->|Verified state change (people, cash, assets)| WMod["3. World Model<br/>(Permanent Relational SQLite)"]
    Triage -->|Identity, mission, decision hierarchy| C["4. Constitution<br/>(Immutable Ratified JSON)"]
```

---

## 2. The 4-Tier Memory Hierarchy

### Tier 1: Ephemeral Discard
- **Definition**: Chit-chat, conversational acknowledgments (`"thanks"`, `"ok"`), transient status checks.
- **Storage**: None (0 bytes). Dropped immediately after processing the response.
- **Retention**: Zero retention.

### Tier 2: Working Memory (`reality_events`)
- **Definition**: Active sprint context, multi-turn conversational follow-ups, recently queried task lists, and temporary draft revisions.
- **Storage**: Local SQLite table `reality_events` with `triage_level = 'WORKING_MEMORY'`.
- **Retention**: **14-Day Rolling TTL**. Cleaned automatically on a weekly schedule via `clean_expired_ephemeral_events()`.

### Tier 3: World Model
- **Definition**: Verified physical and relational state changes: Opportunity CRM updates, double-entry financial postings, Decision Journal entries, Compounding Assets, and Knowledge Graph nodes.
- **Storage**: Authoritative local SQLite tables (`opportunity_crm`, `decision_journal`, `journal_entries`, `compounding_assets`).
- **Retention**: Permanent, with lifecycle state transitions (`Active`, `Superseded`, `Completed`, `Deprecated`).

### Tier 4: Strategic Constitution
- **Definition**: Enduring optimization function, core mission, 4 pillars of success, and decision rules.
- **Storage**: Atomic JSON file (`data/motion/constitution.json`) with an append-only audit log.
- **Retention**: Permanent and immutable without formal human ratification.

---

## 3. Ambient Triage Engine

Ocean classifies incoming messages in a single pass using the `AmbientTriageAnalysis` schema:

```python
class MemoryTriageLevel(str, Enum):
    DISCARD = "DISCARD"              # Ephemeral noise, no reality change
    WORKING_MEMORY = "WORKING_MEMORY" # Ephemeral task context (7-14d rolling)
    WORLD_MODEL = "WORLD_MODEL"       # Strategic/relational state change
    CONSTITUTION = "CONSTITUTION"     # Core invariant/identity update

class AmbientTriageAnalysis(BaseModel):
    triage_level: MemoryTriageLevel = Field(default=MemoryTriageLevel.WORKING_MEMORY)
    reality_changed: bool = Field(default=False)
    extracted_crm: Optional[OpportunityCRMEntry] = None
    extracted_decision: Optional[DecisionJournalEntry] = None
    extracted_finance: Optional[FinanceActionAnalysis] = None
    extracted_task_title: Optional[str] = None
    requires_interruption: bool = Field(default=False)
    intervention_rationale: Optional[str] = None
```

---

## 4. Aggressive Forgetting Implementation

In `app/executive/runtime.py`, the memory vacuum routine executes during maintenance cycles:

```python
def clean_expired_ephemeral_events(self, days_ttl: int = 14) -> int:
    """Aggressively forget old working-memory events exceeding retention TTL."""
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days_ttl)).isoformat()
    with self._lock:
        conn = self._get_connection()
        try:
            cur = conn.execute(
                "DELETE FROM reality_events WHERE triage_level = 'WORKING_MEMORY' AND timestamp < ?;",
                (cutoff,),
            )
            conn.commit()
            deleted_count = cur.rowcount
            if deleted_count > 0:
                logger.info("Aggressive Forget: Cleaned %d expired working memory events.", deleted_count)
            return deleted_count
        finally:
            conn.close()
```

---

## 5. Explicit Knowledge Graph Governance

For long-term conceptual memory, the operator can explicitly govern the knowledge graph via conversational commands:

- `"Forget grad school application notes"` $\rightarrow$ Marks matching nodes as `Deprecated`.
- `"Update memory: I started my MSCS at UMass"` $\rightarrow$ Marks previous academic nodes as `Superseded` and creates an active `UMass MSCS` node.
- `"What do you remember about UMass?"` $\rightarrow$ Queries active nodes and relationships from `ocean_graph.db`.
