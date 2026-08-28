# ADR 001: Double-Entry Ledger Architecture with Zero Stored Balances

**Status:** Approved  
**Date:** 2026-08-15  
**Deciders:** Principal Systems & Finance Engineer  

---

## Context & Problem Statement
Early versions of Ocean tracked finances as single-entry transactions in Notion, maintaining a static `current_balance` property. This approach suffered from balance drift: manual edits, missing records, or unrecorded cash transactions caused stored balances to diverge from reality with zero auditability. Furthermore, multi-currency transfers (e.g. Chase USD $\rightarrow$ ICICI Forex) could not be modeled without artificially inflating income or expense totals.

## Decision
We decided to replace single-entry tracking with a strict **Double-Entry General Ledger** hosted in local SQLite (`data/ocean_finances.db`):
1. **Debit/Credit Parity**: Every financial event must post balanced entries ($\sum \text{Debits} \equiv \sum \text{Credits}$).
2. **Zero Stored Balances**: Account balances are never stored as static columns; they are computed dynamically via SQL view `v_account_balances` ($\sum \text{debits} - \sum \text{credits}$).
3. **Immutable Journal**: Existing journal rows are append-only. Reversals are executed via explicit voiding records.

## Consequences & Trade-offs
### Positive:
- Mathematical impossibility of ghost balances or un-auditable drift.
- Flawless handling of internal transfers (net worth invariant).
- Direct foundation for discrete day-by-day cash runway simulation.

### Negative:
- Slightly more complex parsing logic in `FinanceActionAnalysis` to resolve matching debit and credit account pairs.
