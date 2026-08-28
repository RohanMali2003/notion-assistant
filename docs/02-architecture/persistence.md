# Persistence

Ocean uses a polyglot persistence architecture combining high-integrity local SQLite databases, atomic JSON configuration files, and Notion as a remote visual view layer.

---

## 1. Storage Topology

```mermaid
graph TD
    subgraph LocalSQLite["Local High-Integrity SQLite (WAL Mode)"]
        DB1["data/ocean.db<br/>• Strategic Agenda<br/>• Opportunity CRM<br/>• Decision Journal<br/>• Compounding Assets<br/>• Reality Events"]
        DB2["data/ocean_finances.db<br/>• Accounts & Chart<br/>• Double-Entry Journal<br/>• Merchant Mappings<br/>• Receipt dHashes<br/>• Roommate Debt Ledger"]
        DB3["data/ocean_graph.db<br/>• Knowledge Nodes<br/>• Graph Relations<br/>• Entity Lifecycles"]
    end

    subgraph AtomicJSON["Atomic JSON Stores"]
        J1["data/motion/constitution.json<br/>• Tier 1 Strategic Invariants<br/>• Immutable Audit Log"]
        J2["data/motion/strategic_model/<br/>• Identity, Trajectory, Initiatives"]
    end

    subgraph RemoteNotion["Remote Visual Master (Notion API)"]
        N1["Tasks Tracker DB"]
        N2["Transactions & Budgets DB"]
        N3["Subjects & Resources DB"]
        N4["Substack & Ramblings DB"]
        N5["LeetCode Mastery DB"]
    end

    Runtime["Ocean Executive Runtime & Execution Engines"] --> LocalSQLite
    Runtime --> AtomicJSON
    Runtime --> RemoteNotion
```

---

## 2. SQLite Database Schemas & Indexing

### 1. Executive Database (`data/ocean.db`)
- `strategic_agenda`: Rank (`PK`), Title, Description, Horizon Months, Is Active.
- `opportunity_crm`: ID (`PK`), Person/Org, Affiliation, Upside, Depth, Status, Next Move, Mutual Interests, Last Touchpoint, Linked Agenda ID, Created At, Updated At.
  - *Indexes*: `idx_crm_status (status)`
- `decision_journal`: ID (`PK`), Decision, Strategic Agenda Item, Reason, Alternatives Rejected (`JSON`), Underlying Assumptions (`JSON`), Prediction, Confidence, Created At, Review Date, Outcome Post-Mortem, Status.
  - *Indexes*: `idx_decision_review (review_date, status)`
- `compounding_assets`: ID (`PK`), Name, Category, Value Summary, Trend, Threats, Maintenance Action, Updated At.
- `reality_events`: ID (`PK`), Raw Text, Triage Level, Reality Changed, Payload (`JSON`), Timestamp.
  - *Indexes*: `idx_events_ts (timestamp)`

### 2. Double-Entry Finances Database (`data/ocean_finances.db`)
- `accounts`: Account ID (`PK`), Name, Type (`ASSET`, `LIABILITY`, `EQUITY`, `INCOME`, `EXPENSE`), Currency (`USD`, `INR`), Is Active.
- `journal_entries`: Entry ID (`PK`), Transaction ID, Account ID (`FK`), Entry Type (`DEBIT`, `CREDIT`), Amount, Date ISO, Merchant, Category, Memo, Idempotency Key, Voided Flag.
  - *Indexes*: `idx_journal_txn (transaction_id)`, `idx_journal_account (account_id)`, `idx_journal_date (date_iso)`
- `v_account_balances` (Dynamic View): Computes $\sum \text{Debits} - \sum \text{Credits}$ per account on demand.
- `receipt_hashes`: Receipt Hash (`PK`, 64-bit dHash), Transaction ID, Merchant, Amount, Timestamp.
- `debt_simplification_nodes`: Counterparty, Balance, Currency, Last Updated.

### 3. Knowledge Graph Database (`data/ocean_graph.db`)
- `knowledge_nodes`: Node ID (`PK`), Label, Entity Type, Content, Status (`Active`, `Superseded`, `Completed`, `Deprecated`), Created At, Updated At.
- `knowledge_edges`: Edge ID (`PK`), Source Node ID (`FK`), Target Node ID (`FK`), Relation Type (`RELATES_TO`, `SUPERSEDES`, `REQUIRES`), Weight.

---

## 3. Atomic File Operations

To prevent data corruption during power interruptions or concurrent process writes, JSON stores are mutated using an **atomic rename protocol**:

```mermaid
sequenceDiagram
    autonumber
    participant Engine as Constitution Engine
    participant Temp as Temp File (NamedTemporaryFile)
    participant Disk as Target File (constitution.json)

    Engine->>Temp: 1. Write Updated JSON Payload
    Engine->>Temp: 2. Flush & fsync to Disk
    Engine->>Disk: 3. Atomic os.replace / shutil.move (Temp -> Target)
    Note over Disk: Swap completes in single OS inode operation (0% corrupt risk)
```

---

## 4. Notion Synchronization Protocol

Ocean treats Notion as a rich visual view layer. The synchronization rules ensure data consistency:

1. **Transactional Directionality**:
   - Finances: SQLite is authoritative $\rightarrow$ Reconciled postings push to Notion.
   - Tasks: Notion is authoritative $\rightarrow$ Cached locally in SQLite for fast search.
   - LeetCode: GitHub pushes $\rightarrow$ Evaluated by Ocean $\rightarrow$ Logged to Notion DB.
2. **Schema Resilience & Caching**:
   - `app/notion_schema_engine.py` inspects database schemas on boot and caches property IDs, preventing breakage if column names are cosmetically renamed in the UI.
3. **Resilient HTTP Backoff**:
   - The Notion API client (`app/notion_client.py`) wraps all calls in jittered exponential backoff with circuit breakers against Notion rate limits ($3\text{ req/s}$).
