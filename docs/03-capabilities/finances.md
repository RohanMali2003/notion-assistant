# Capability: Finances 2.0

Finances 2.0 is an authoritative, double-entry personal financial operating system with discrete day-by-day cash flow simulation, roommate debt simplification, and perceptual receipt vision.

---

## 1. Purpose

Traditional personal finance tools rely on single-entry logging or delayed bank scraping that breaks frequently. They store static balance numbers that cannot be audited, fail to model multi-currency transfers (USD/INR), and provide simplistic monthly averages rather than exact cash runway forecasting.

Finances 2.0 treats financial stability as the bedrock of cognitive independence. It enforces mathematical double-entry accounting where every balance is derived dynamically from an immutable transaction journal.

---

## 2. Philosophy

- **Optimizes For**:
  - Strict double-entry balance parity ($\sum \text{Debits} \equiv \sum \text{Credits}$).
  - Zero stored balances (all balances derived on demand via `v_account_balances`).
  - Discrete day-by-day timeline simulation for runway days to $0.00.
  - Roommate debt minimization using greedy settlement graphs.
  - Multi-currency integrity (USD and INR with FX provenance).
- **Intentionally Does NOT Optimize For**:
  - High-frequency stock trading or automated portfolio rebalancing.
  - Direct execution of bank wire transfers (requires human authorization).

---

## 3. Responsibilities

### In-Scope
- Managing the authoritative SQLite double-entry journal (`data/ocean_finances.db`).
- Tracking Assets (Checking, Forex, Cash), Liabilities (Credit Cards), Equity, Income, and Expenses.
- Simulating cash runway day-by-day incorporating recurring stipends, rent commitments, and variable burn.
- Splitting expenses with roommates and simplifying net repayment transfers.
- Normalizing noisy merchant strings and preventing duplicate receipts via 64-bit perceptual hashing (`dHash`).

### Out-of-Scope
- Storing unverified static balances without transaction logs.
- Direct automated execution of ACH payments.

---

## 4. Mental Model

Think of Finances 2.0 as a **Personal CFO and Double-Entry Ledger OS**. When you spend money, split a restaurant bill, or transfer funds across currencies, Ocean records balanced debits and credits, updates your envelope burn pacing, and recalculates your exact runway.

---

## 5. User Experience

- **Expense**: `"spent $45 at Stop & Shop on groceries using Chase"`
- **Bill Split**: `"dinner was $90 with Rehan and Alex, I paid with Discover"`
- **Settlement**: `"Rehan paid me back $30"`
- **Transfer**: `"transferred $500 from Chase to Forex card"`
- **Analytics**: `"How much did I spend at Costco this year?"` or `"Why is my runway shorter?"`
- **Receipt Photo**: Sends an image $\rightarrow$ Ocean extracts merchant, total, line items, and logs balanced transaction.

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Router as Ingress
    participant Parser as Stage 1 & 2 Parsers
    participant Ledger as Ledger OS (app/finance/ledger.py)
    participant Forecast as Forecast Service
    participant Notion as Notion Sync

    User->>Router: "Spent $45 at Trader Joe's on groceries with Chase"
    Router->>Parser: Extract FinanceActionAnalysis
    Parser->>Ledger: post_transaction(DR: Groceries $45, CR: Chase $45)
    Ledger->>Ledger: Verify Parity & Write Journal Entry
    Ledger->>Forecast: Recalculate Runway Days
    Ledger->>Notion: Async Push Reconciled Transaction
    Ledger-->>User: "✅ Recorded $45.00 at Trader Joe's. Runway: 138 days."
```

---

## 7. Subsystem Relationships

- **Capital Vector**: Current liquid runway and net savings rate feed directly into $C_{\text{Financial}}$.
- **Event Bus**: Emits `EXPENSE_LOGGED` events to update budget pacing and cognitive load metrics.
- **Notion Sync**: Pushes reconciled transactions to the user-facing Notion Transactions DB.
- **Receipt Service**: Perceptual image hashing (`dHash`) guards against duplicate receipt logging.

---

## 8. Data Model

```mermaid
erDiagram
    ACCOUNTS ||--o{ JOURNAL_ENTRIES : contains
    ACCOUNTS {
        string id PK
        string name
        string type "ASSET | LIABILITY | EQUITY | INCOME | EXPENSE"
        string currency "USD | INR"
        int is_active
    }
    JOURNAL_ENTRIES {
        string entry_id PK
        string transaction_id
        string account_id FK
        string entry_type "DEBIT | CREDIT"
        float amount
        string date_iso
        string merchant
        string category
        string idempotency_key
        int is_voided
    }
    RECEIPT_HASHES {
        string hash_val PK "64-bit dHash"
        string transaction_id
        string merchant
        float amount
    }
```

---

## 9. Examples

### Good Example (Multi-Party Bill Split)
```
User: "Dinner at Blue Wall was $48 with Rehan, Alex, and Dev. I paid with Discover."
Ocean: "✅ Split Transaction Logged: Blue Wall ($48.00)
- Discover it Credit Card: -$48.00
- Rehan Receivable: +$12.00
- Alex Receivable: +$12.00
- Dev Receivable: +$12.00
- Your Net Share: $12.00 (☕ Food & Dining)"
```

### Good Example (Roommate Debt Settlement)
```
User: "Rehan paid me back $12"
Ocean: "✅ Settlement Recorded:
- Rehan Receivable: $0.00 (Cleared)
- Chase Checking: +$12.00
All roommate balances settled."
```

---

## 10. Tradeoffs

- **Double-Entry SQLite vs. Simple Notion Columns**: Double-entry requires strict debit/credit pairs for every action. This trades minor internal code complexity for absolute mathematical correctness and zero ghost balances.
- **Discrete Event Simulation vs. Linear Averages**: Simulating day-by-day cash flow requires projecting future dates, but prevents the catastrophic risk of assuming an average monthly burn when major tuition/rent payments are due next week.

---

## 11. Future Evolution

- **Automated Live FX Feed**: Automated real-time USD/INR exchange rate updates for international remittances.
- **Predictive Envelope Alerting**: Proactively warning the operator mid-month if discretionary burn rate will exhaust category envelopes ahead of schedule.
