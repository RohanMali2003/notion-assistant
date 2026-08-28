# Engineering: Migrations & Schema Evolution

How Ocean manages SQLite database schema evolution, dynamic view updates, and data migrations safely across versions.

---

## 1. Migration Philosophy

Because Ocean uses embedded SQLite databases running in production, migrations must be:
1. **Fully Automated on Boot**: Handled seamlessly inside `_init_db()` without requiring manual CLI migration tools.
2. **Strictly Idempotent**: Safe to run repeatedly across server restarts (`IF NOT EXISTS`, `ON CONFLICT`).
3. **Zero-Downtime Safe**: Executed within single SQLite transactions with WAL mode enabled.

---

## 2. Schema Evolution Patterns

Ocean employs two complementary migration patterns:

### Pattern A: Boot-Time DDL Verification & Pragmas
On application startup, each database manager executes its DDL script wrapped in an exclusive lock:

```python
def _init_db(self) -> None:
    with self._lock:
        conn = self._get_connection()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS strategic_agenda (...);
                CREATE TABLE IF NOT EXISTS opportunity_crm (...);
                CREATE TABLE IF NOT EXISTS decision_journal (...);
                CREATE INDEX IF NOT EXISTS idx_crm_status ON opportunity_crm(status);
                """
            )
            conn.commit()
        finally:
            conn.close()
```

### Pattern B: SQLite User Version Pragmas
For structural alterations (e.g. adding new columns or backfilling data), Ocean inspects `PRAGMA user_version`:

```python
def _migrate_schema(self, conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    version = cur.execute("PRAGMA user_version;").fetchone()[0]
    
    if version < 1:
        # Migration v1: Add idempotency_key to journal_entries
        cur.execute("ALTER TABLE journal_entries ADD COLUMN idempotency_key TEXT;")
        cur.execute("PRAGMA user_version = 1;")
        conn.commit()
        
    if version < 2:
        # Migration v2: Recreate v_account_balances view
        cur.execute("DROP VIEW IF EXISTS v_account_balances;")
        cur.execute(CREATE_VIEW_ACCOUNT_BALANCES_SQL)
        cur.execute("PRAGMA user_version = 2;")
        conn.commit()
```

---

## 3. Dynamic View Recreation

SQLite views (like `v_account_balances`) are dropped and recreated during bootstrap if the underlying query changes, ensuring zero stored balance drift without altering physical transaction rows.

---

## 4. Point-in-Time SQLite Backups

To create zero-risk backups of active databases during runtime without stopping the web service, use the SQLite Online Backup API:

```python
import sqlite3

def backup_database(source_db_path: str, backup_dest_path: str) -> None:
    """Create a consistent point-in-time backup while database is live."""
    source_conn = sqlite3.connect(source_db_path)
    dest_conn = sqlite3.connect(backup_dest_path)
    with dest_conn:
        source_conn.backup(dest_conn, pages=100, sleep=0.01)
    dest_conn.close()
    source_conn.close()
```
