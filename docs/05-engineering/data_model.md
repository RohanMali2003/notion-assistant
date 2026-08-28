# Engineering: Data Model

A comprehensive technical reference for all persistent database schemas, DDL definitions, Pydantic validation contracts, and retention policies.

---

## 1. Executive Database (`data/ocean.db`)

### 1.1 `strategic_agenda`
Tracks the active top 5 battle priorities.

```sql
CREATE TABLE IF NOT EXISTS strategic_agenda (
    rank INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    target_horizon_months INTEGER DEFAULT 6,
    is_active INTEGER DEFAULT 1
);
```

### 1.2 `opportunity_crm`
Venture-capital style relationship and opportunity tracker.

```sql
CREATE TABLE IF NOT EXISTS opportunity_crm (
    id TEXT PRIMARY KEY,
    person_or_org TEXT NOT NULL,
    affiliation TEXT,
    potential_upside TEXT NOT NULL,
    relationship_depth TEXT DEFAULT 'Warm',
    status TEXT DEFAULT 'Active',
    next_move TEXT,
    mutual_interests TEXT,
    introduced_by TEXT,
    last_touchpoint TEXT,
    linked_agenda_item_id INTEGER,
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_crm_status ON opportunity_crm(status);
```

### 1.3 `decision_journal`
Compounding judgment journal with 6-month calibration loops.

```sql
CREATE TABLE IF NOT EXISTS decision_journal (
    id TEXT PRIMARY KEY,
    decision TEXT NOT NULL,
    strategic_agenda_item TEXT,
    reason TEXT NOT NULL,
    alternatives_rejected TEXT, -- JSON Array
    underlying_assumptions TEXT, -- JSON Array
    prediction TEXT NOT NULL,
    confidence TEXT DEFAULT 'HIGH',
    created_at TEXT NOT NULL,
    review_date TEXT,
    outcome_post_mortem TEXT,
    status TEXT DEFAULT 'PENDING_REVIEW'
);

CREATE INDEX IF NOT EXISTS idx_decision_review ON decision_journal(review_date, status);
```

### 1.4 `compounding_assets`
Leverage asset registry tracking capital health.

```sql
CREATE TABLE IF NOT EXISTS compounding_assets (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    current_value_summary TEXT NOT NULL,
    trend TEXT DEFAULT 'Compounding',
    threats TEXT,
    maintenance_action TEXT,
    updated_at TEXT NOT NULL
);
```

### 1.5 `reality_events`
14-day working memory buffer for contextual execution.

```sql
CREATE TABLE IF NOT EXISTS reality_events (
    id TEXT PRIMARY KEY,
    raw_text TEXT NOT NULL,
    triage_level TEXT NOT NULL,
    reality_changed INTEGER DEFAULT 0,
    extracted_payload TEXT, -- JSON
    timestamp TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_events_ts ON reality_events(timestamp);
```

---

## 2. Finances 2.0 Database (`data/ocean_finances.db`)

### 2.1 `accounts`
Chart of accounts supporting multi-currency and asset classification.

```sql
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL, -- 'ASSET', 'LIABILITY', 'EQUITY', 'INCOME', 'EXPENSE'
    currency TEXT DEFAULT 'USD',
    is_active INTEGER DEFAULT 1
);
```

### 2.2 `journal_entries`
Immutable double-entry journal postings.

```sql
CREATE TABLE IF NOT EXISTS journal_entries (
    entry_id TEXT PRIMARY KEY,
    transaction_id TEXT NOT NULL,
    account_id TEXT NOT NULL REFERENCES accounts(id),
    entry_type TEXT NOT NULL, -- 'DEBIT' or 'CREDIT'
    amount REAL NOT NULL,
    date_iso TEXT NOT NULL,
    merchant TEXT,
    category TEXT,
    memo TEXT,
    idempotency_key TEXT UNIQUE,
    is_voided INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_journal_txn ON journal_entries(transaction_id);
CREATE INDEX IF NOT EXISTS idx_journal_acc ON journal_entries(account_id);
CREATE INDEX IF NOT EXISTS idx_journal_date ON journal_entries(date_iso);
```

### 2.3 `v_account_balances` (Dynamic Balance View)
Enforces zero stored balances by calculating account state dynamically:

```sql
CREATE VIEW IF NOT EXISTS v_account_balances AS
SELECT 
    a.id AS account_id,
    a.name AS account_name,
    a.type AS account_type,
    a.currency AS currency,
    COALESCE(SUM(CASE 
        WHEN a.type IN ('ASSET', 'EXPENSE') THEN 
            CASE WHEN j.entry_type = 'DEBIT' THEN j.amount ELSE -j.amount END
        ELSE 
            CASE WHEN j.entry_type = 'CREDIT' THEN j.amount ELSE -j.amount END
    END), 0.0) AS balance
FROM accounts a
LEFT JOIN journal_entries j ON a.id = j.account_id AND j.is_voided = 0
GROUP BY a.id, a.name, a.type, a.currency;
```

---

## 3. Knowledge Graph Database (`data/ocean_graph.db`)

### 3.1 `knowledge_nodes` & `knowledge_edges`

```sql
CREATE TABLE IF NOT EXISTS knowledge_nodes (
    id TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    content TEXT,
    status TEXT DEFAULT 'ACTIVE', -- 'ACTIVE', 'SUPERSEDED', 'COMPLETED', 'DEPRECATED'
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS knowledge_edges (
    id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES knowledge_nodes(id),
    target_id TEXT NOT NULL REFERENCES knowledge_nodes(id),
    relation_type TEXT NOT NULL, -- 'RELATES_TO', 'SUPERSEDES', 'REQUIRES'
    weight REAL DEFAULT 1.0
);
```
