# Capability: Knowledge Graph & Memory Governance

The Knowledge Graph subsystem provides structured, entity-relationship memory with explicit lifecycle state transitions, entity supersession, and conversational governance.

---

## 1. Purpose

Unstructured vector embeddings lump outdated facts, temporary ideas, and permanent preferences into a single flat vector index. When an operator updates their situation (*"I am no longer applying to grad school; I am now enrolled at UMass"*), flat vector retrieval frequently surfaces stale, contradictory information.

Ocean solves this with a **SQLite-backed Knowledge Graph** (`data/ocean_graph.db`) that explicitly models entity states, relationships, and supersession links.

---

## 2. Philosophy

- **Optimizes For**:
  - Explicit entity lifecycle states (`Active`, `Superseded`, `Completed`, `Deprecated`).
  - Strict provenance and edge-type relationships (`RELATES_TO`, `SUPERSEDES`, `REQUIRES`).
  - Conversational memory governance (`"forget"`, `"update memory"`).
- **Intentionally Does NOT Optimize For**:
  - Unbounded semantic vector hoarding of raw chat logs.
  - Opaque, un-auditable latent memory embeddings.

---

## 3. Responsibilities

### In-Scope
- Storing entities and directional relations in local SQLite tables (`knowledge_nodes`, `knowledge_edges`).
- Managing node lifecycle state transitions.
- Executing explicit memory governance commands (`FORGET`, `UPDATE_STATUS`, `INSPECT_MEMORY`).
- Providing semantic and relational context to the Executive Runtime during deliberations.

### Out-of-Scope
- Storing transactional financial records (handled by [Finances 2.0](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/finances.md)).
- Replacing the authoritative Notion Tasks Tracker DB.

---

## 4. Mental Model

Think of this subsystem as a **Structured Concept & Entity Ledger**. When you learn a new concept, change a career milestone, or deprecate an old workflow, Ocean updates the graph nodes and marks obsolete nodes as `Superseded` so they never contaminate future reasoning.

---

## 5. User Experience

- **Forget**: `"Forget grad school application notes"` $\rightarrow$ Marks matching nodes as `Deprecated`.
- **Update**: `"Update memory: I started my MSCS at UMass"` $\rightarrow$ Marks undergrad nodes as `Superseded` and creates an active UMass entity.
- **Inspect**: `"What do you remember about UMass?"` $\rightarrow$ Returns active entities, advisors, and associated research topics.

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Router as Ingress
    participant Parser as MemoryGovernanceAnalysis
    participant Graph as Graph Memory Service
    participant DB as SQLite (ocean_graph.db)

    User->>Router: "Update memory: My primary research focus is now Memory Profiling"
    Router->>Parser: Parse MemoryGovernanceAnalysis (Action: UPDATE_STATUS)
    Parser->>Graph: update_entity_status('Research Focus', 'Memory Profiling')
    Graph->>DB: Mark old 'Research Focus' node -> SUPERSEDED
    Graph->>DB: Insert new node 'Memory Profiling' -> ACTIVE
    Graph->>DB: Insert Edge (New Node SUPERSEDES Old Node)
    Graph-->>User: "🧠 Memory Updated: Research Focus set to 'Memory Profiling' (previous focus superseded)."
```

---

## 7. Subsystem Relationships

- **Ambient Triage**: Routes strategic concepts into the World Model and Knowledge Graph.
- **Search Service**: Performs hybrid lexical and graph-traversal searches across entities.
- **Executive Runtime**: Injects active graph entities into Chief of Staff council prompts for grounded context.

---

## 8. Data Model

```mermaid
erDiagram
    KNOWLEDGE_NODES ||--o{ KNOWLEDGE_EDGES : source
    KNOWLEDGE_NODES ||--o{ KNOWLEDGE_EDGES : target
    KNOWLEDGE_NODES {
        string id PK
        string label
        string entity_type "Concept | Preference | Organization | Milestone"
        string content
        string status "ACTIVE | SUPERSEDED | COMPLETED | DEPRECATED"
        string created_at
        string updated_at
    }
    KNOWLEDGE_EDGES {
        string id PK
        string source_id FK
        string target_id FK
        string relation_type "RELATES_TO | SUPERSEDES | REQUIRES"
        float weight
    }
```

---

## 9. Examples

### Good Example (Inspect Memory)
```
User: "What do you remember about UMass CICS?"
Ocean: "🧠 Active Knowledge Graph Nodes for 'UMass CICS':
• Entity: UMass CICS (Organization) [Active]
  - Role: MS in Computer Science Student
  - Key Contacts: Prof. Emery Berger, Prof. Arun Venkataramani
  - Active Labs: Distributed Systems Lab, PLASMA Lab
  - Focus Area: Memory Profilers & Systems Engineering"
```

---

## 10. Tradeoffs

- **Explicit Relational Graph vs. Flat Vector Store**: Graph nodes require structured extraction, which takes slightly more parsing time than raw chunk embedding, but guarantees zero contradictory hallucinations.

---

## 11. Future Evolution

- **Multi-Hop Traversal Queries**: Enabling queries like *"Show all faculty connected to Distributed Systems who have active grants"* via recursive SQL CTE graph traversals.
