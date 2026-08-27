"""Finances 2.0: SQLite Double-Entry Ledger Core & Migration Engine."""

import json
import logging
import os
import shutil
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from app.finance.models import (
    AccountCreate,
    AccountRecord,
    AccountTypeEnum,
    JournalEntryCreate,
    JournalEntryRecord,
    JournalEntryStatusEnum,
    JournalEntryTypeEnum,
    PostingCreate,
    PostingRecord,
)

logger = logging.getLogger("notion-assistant.finance.ledger")

DEFAULT_DB_PATH = os.path.join("data", "ocean_finances.db")
DEFAULT_USD_INR_FX = 87.0


# -----------------------------------------------------------------------------
# Migration Scripts (Numbered, Immutable)
# -----------------------------------------------------------------------------

MIGRATIONS: List[Tuple[int, str, str]] = [
    (
        1,
        "001_initial_double_entry_schema",
        """
        -- Version tracking
        CREATE TABLE IF NOT EXISTS _schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            applied_at REAL NOT NULL
        );

        -- Accounts (Zero stored balance)
        CREATE TABLE IF NOT EXISTS accounts (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL,
            currency TEXT NOT NULL DEFAULT 'USD',
            institution TEXT,
            credit_limit REAL,
            statement_day INTEGER,
            due_day INTEGER,
            apr REAL,
            notes TEXT,
            status TEXT NOT NULL DEFAULT 'ACTIVE',
            created_at REAL NOT NULL
        );

        -- Journal Entries
        CREATE TABLE IF NOT EXISTS journal_entries (
            id TEXT PRIMARY KEY,
            entry_date TEXT NOT NULL,
            description TEXT NOT NULL,
            entry_type TEXT NOT NULL DEFAULT 'TRANSACTION',
            status TEXT NOT NULL DEFAULT 'POSTED',
            source_ref TEXT,
            idempotency_key TEXT UNIQUE,
            created_at REAL NOT NULL
        );

        -- Postings (Strict non-negative Debit / Credit)
        CREATE TABLE IF NOT EXISTS postings (
            id TEXT PRIMARY KEY,
            entry_id TEXT NOT NULL,
            account_id TEXT NOT NULL,
            debit_amount REAL NOT NULL DEFAULT 0.0 CHECK(debit_amount >= 0.0),
            credit_amount REAL NOT NULL DEFAULT 0.0 CHECK(credit_amount >= 0.0),
            currency TEXT NOT NULL DEFAULT 'USD',
            fx_rate REAL NOT NULL DEFAULT 1.0,
            usd_amount REAL NOT NULL,
            inr_amount REAL NOT NULL,
            memo TEXT,
            FOREIGN KEY (entry_id) REFERENCES journal_entries(id) ON DELETE CASCADE,
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        );

        -- Dynamic Account Balances View
        CREATE VIEW IF NOT EXISTS v_account_balances AS
        SELECT 
            a.id AS account_id,
            a.name AS account_name,
            a.type AS account_type,
            a.currency AS currency,
            CASE 
                WHEN a.type IN (
                    'ASSET_CASH', 'ASSET_CHECKING', 'ASSET_SAVINGS', 'ASSET_HYSA', 
                    'ASSET_FOREX', 'ASSET_BROKERAGE', 'ASSET_CRYPTO', 'ASSET_RETIREMENT', 'EXPENSE'
                )
                THEN COALESCE(SUM(CASE WHEN j.status = 'POSTED' THEN p.debit_amount - p.credit_amount ELSE 0.0 END), 0.0)
                ELSE COALESCE(SUM(CASE WHEN j.status = 'POSTED' THEN p.credit_amount - p.debit_amount ELSE 0.0 END), 0.0)
            END AS balance
        FROM accounts a
        LEFT JOIN postings p ON a.id = p.account_id
        LEFT JOIN journal_entries j ON p.entry_id = j.id
        GROUP BY a.id;

        -- Budgets (Planning Overlay)
        CREATE TABLE IF NOT EXISTS budgets (
            id TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            monthly_limit_usd REAL NOT NULL,
            month_str TEXT NOT NULL,
            notes TEXT,
            created_at REAL NOT NULL,
            UNIQUE(category, month_str)
        );

        -- Financial Goals & Sinking Funds
        CREATE TABLE IF NOT EXISTS goals (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            target_amount_usd REAL NOT NULL,
            current_amount_usd REAL NOT NULL DEFAULT 0.0,
            target_date TEXT,
            category TEXT,
            status TEXT NOT NULL DEFAULT 'IN_PROGRESS',
            notes TEXT,
            created_at REAL NOT NULL
        );

        -- Subscriptions & Recurring Bills
        CREATE TABLE IF NOT EXISTS subscriptions (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            cost_usd REAL NOT NULL,
            billing_frequency TEXT NOT NULL DEFAULT 'Monthly',
            billing_day INTEGER DEFAULT 1,
            payment_method TEXT,
            status TEXT NOT NULL DEFAULT 'Active',
            notes TEXT,
            last_billed_at TEXT,
            created_at REAL NOT NULL
        );

        -- Merchant Normalization & Versioned Aliases
        CREATE TABLE IF NOT EXISTS merchant_aliases (
            raw_merchant TEXT PRIMARY KEY,
            canonical_merchant TEXT NOT NULL,
            category TEXT NOT NULL,
            confidence REAL NOT NULL DEFAULT 1.0,
            times_confirmed INTEGER NOT NULL DEFAULT 1,
            last_confirmed_at REAL NOT NULL,
            previous_category TEXT,
            updated_by TEXT DEFAULT 'system'
        );

        -- Audit Trail Log
        CREATE TABLE IF NOT EXISTS audit_log (
            id TEXT PRIMARY KEY,
            entity_type TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            action TEXT NOT NULL,
            actor TEXT NOT NULL DEFAULT 'ocean',
            old_value_json TEXT,
            new_value_json TEXT,
            reason TEXT,
            timestamp REAL NOT NULL
        );

        -- Financial Habit Memory
        CREATE TABLE IF NOT EXISTS financial_habits (
            id TEXT PRIMARY KEY,
            habit_key TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            weight REAL NOT NULL DEFAULT 1.0,
            last_observed_at REAL NOT NULL,
            details_json TEXT
        );

        -- Indexes
        CREATE INDEX IF NOT EXISTS idx_postings_entry ON postings(entry_id);
        CREATE INDEX IF NOT EXISTS idx_postings_account ON postings(account_id);
        CREATE INDEX IF NOT EXISTS idx_journal_entries_date ON journal_entries(entry_date);
        CREATE INDEX IF NOT EXISTS idx_journal_entries_status ON journal_entries(status);
        """,
    ),
]


class FinanceLedgerEngine:
    """ACID-compliant SQLite Double-Entry Ledger Core."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        dir_name = os.path.dirname(self.db_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        self._run_migrations()
        self._seed_default_accounts_if_empty()

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # PRAGMA performance & reliability settings
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA foreign_keys=ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _backup_database(self) -> None:
        """Create timestamped pre-migration backup of SQLite database."""
        if not os.path.exists(self.db_path):
            return
        try:
            ts = int(time.time())
            backup_path = f"{self.db_path}.backup_{ts}"
            shutil.copy2(self.db_path, backup_path)
            logger.info("Created SQLite backup: %s", backup_path)
        except Exception as exc:
            logger.warning("Failed to create SQLite backup: %s", exc)

    def _run_migrations(self) -> None:
        """Apply versioned migrations in order."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("CREATE TABLE IF NOT EXISTS _schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at REAL NOT NULL);")
            cursor.execute("SELECT version FROM _schema_migrations ORDER BY version ASC;")
            applied_versions = {row["version"] for row in cursor.fetchall()}

            for version, name, script in MIGRATIONS:
                if version not in applied_versions:
                    logger.info("Applying migration %d: %s", version, name)
                    self._backup_database()
                    cursor.executescript(script)
                    cursor.execute(
                        "INSERT INTO _schema_migrations (version, name, applied_at) VALUES (?, ?, ?);",
                        (version, name, time.time()),
                    )

    def _seed_default_accounts_if_empty(self) -> None:
        """Seed foundational asset, liability, equity, and standard expense accounts."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM accounts;")
            if cursor.fetchone()["cnt"] > 0:
                return

            now = time.time()
            seed_accounts = [
                # Assets
                ("acc_chase_checking", "Chase Total Checking", AccountTypeEnum.ASSET_CHECKING.value, "USD", "Chase", None, None, None, "Primary US checking account"),
                ("acc_discover_cc", "Discover it Credit Card", AccountTypeEnum.LIABILITY_CREDIT_CARD.value, "USD", "Discover", 1500.0, 25, 20, "Student cashback credit card"),
                ("acc_icici_forex", "ICICI Forex Card", AccountTypeEnum.ASSET_FOREX.value, "USD", "ICICI Bank", None, None, None, "Travel forex card for US arrival"),
                ("acc_cash_usd", "Cash USD", AccountTypeEnum.ASSET_CASH.value, "USD", "Physical Cash", None, None, None, "Cash on hand"),
                ("acc_hdfc_savings", "HDFC Savings INR", AccountTypeEnum.ASSET_SAVINGS.value, "INR", "HDFC Bank", None, None, None, "Indian bank savings account"),
                ("acc_split_ledger", "Roommate Split Ledger", AccountTypeEnum.ASSET_CHECKING.value, "USD", "Internal", None, None, None, "Roommate receivables & IOUs"),
                # Equity & Retained Earnings
                ("acc_equity_opening", "Opening Balances Equity", AccountTypeEnum.EQUITY.value, "USD", None, None, None, None, "Equity balancing account"),
                # Incomes
                ("acc_inc_stipend", "Income:Stipend & Salary", AccountTypeEnum.INCOME.value, "USD", None, None, None, None, "Graduate fellowship / RA / TA stipend"),
                ("acc_inc_other", "Income:Other & Wire", AccountTypeEnum.INCOME.value, "USD", None, None, None, None, "Other deposits & remittances"),
                # Expenses
                ("acc_exp_groceries", "Expense:Groceries", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Groceries & Supermarket"),
                ("acc_exp_dining", "Expense:Food & Dining", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Dining hall, cafes, restaurants"),
                ("acc_exp_housing", "Expense:Housing & Rent", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Apartment rent & security deposit"),
                ("acc_exp_tuition", "Expense:Tuition & Uni Fees", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Bursar bills, SEVIS, health fees"),
                ("acc_exp_tech", "Expense:Tech & Electronics", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Hardware, laptops, gadgets"),
                ("acc_exp_transport", "Expense:Transport & Transit", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "PVTA, Uber, Lyft, flights"),
                ("acc_exp_books", "Expense:Books & Supplies", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Textbooks & stationary"),
                ("acc_exp_health", "Expense:Health & Insurance", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Health insurance & pharmacy"),
                ("acc_exp_subs", "Expense:Subscriptions & Utilities", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Mint mobile, electricity, AI tools"),
                ("acc_exp_travel", "Expense:Travel & Relocation", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "Airfare, baggage, relocation"),
                ("acc_exp_misc", "Expense:Miscellaneous", AccountTypeEnum.EXPENSE.value, "USD", None, None, None, None, "General miscellaneous expenses"),
            ]

            for acc_id, name, atype, cur, inst, limit, sday, dday, notes in seed_accounts:
                cursor.execute(
                    """
                    INSERT INTO accounts (id, name, type, currency, institution, credit_limit, statement_day, due_day, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (acc_id, name, atype, cur, inst, limit, sday, dday, notes, now),
                )

    # -------------------------------------------------------------------------
    # Account Management
    # -------------------------------------------------------------------------

    def create_account(self, account: AccountCreate) -> AccountRecord:
        """Create a new ledger account."""
        acc_id = account.id or f"acc_{uuid.uuid4().hex[:12]}"
        now = time.time()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO accounts (id, name, type, currency, institution, credit_limit, statement_day, due_day, apr, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    acc_id,
                    account.name,
                    account.type.value if hasattr(account.type, "value") else str(account.type),
                    account.currency,
                    account.institution,
                    account.credit_limit,
                    account.statement_day,
                    account.due_day,
                    account.apr,
                    account.notes,
                    now,
                ),
            )
        return self.get_account(acc_id)  # type: ignore

    def get_account(self, account_id_or_name: str) -> Optional[AccountRecord]:
        """Fetch account record by ID or Name with dynamically calculated balance."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT a.*, COALESCE(v.balance, 0.0) AS calculated_balance
                FROM accounts a
                LEFT JOIN v_account_balances v ON a.id = v.account_id
                WHERE a.id = ? OR LOWER(a.name) = LOWER(?);
                """,
                (account_id_or_name, account_id_or_name),
            )
            row = cursor.fetchone()
            if not row:
                return None
            return AccountRecord(
                id=row["id"],
                name=row["name"],
                type=AccountTypeEnum(row["type"]),
                currency=row["currency"],
                institution=row["institution"],
                credit_limit=row["credit_limit"],
                statement_day=row["statement_day"],
                due_day=row["due_day"],
                apr=row["apr"],
                notes=row["notes"],
                status=row["status"],
                created_at=row["created_at"],
                calculated_balance=round(float(row["calculated_balance"]), 2),
            )

    def get_all_accounts(self, include_archived: bool = False) -> List[AccountRecord]:
        """Fetch all accounts with calculated balances."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            status_clause = "" if include_archived else "WHERE a.status = 'ACTIVE'"
            cursor.execute(
                f"""
                SELECT a.*, COALESCE(v.balance, 0.0) AS calculated_balance
                FROM accounts a
                LEFT JOIN v_account_balances v ON a.id = v.account_id
                {status_clause}
                ORDER BY a.type, a.name;
                """
            )
            records = []
            for row in cursor.fetchall():
                records.append(
                    AccountRecord(
                        id=row["id"],
                        name=row["name"],
                        type=AccountTypeEnum(row["type"]),
                        currency=row["currency"],
                        institution=row["institution"],
                        credit_limit=row["credit_limit"],
                        statement_day=row["statement_day"],
                        due_day=row["due_day"],
                        apr=row["apr"],
                        notes=row["notes"],
                        status=row["status"],
                        created_at=row["created_at"],
                        calculated_balance=round(float(row["calculated_balance"]), 2),
                    )
                )
            return records

    # -------------------------------------------------------------------------
    # Journal Entries & Postings (Atomic Double-Entry)
    # -------------------------------------------------------------------------

    def post_journal_entry(self, entry: JournalEntryCreate) -> JournalEntryRecord:
        """Atomic double-entry journal posting with debit/credit balancing validation."""
        # 1. Idempotency Gate
        if entry.idempotency_key:
            existing = self.get_journal_entry_by_idempotency(entry.idempotency_key)
            if existing:
                logger.info("Idempotent hit for key: %s", entry.idempotency_key)
                return existing

        # 2. Strict Debit / Credit Balancing Validation
        total_debits = sum(round(p.debit_amount, 4) for p in entry.postings)
        total_credits = sum(round(p.credit_amount, 4) for p in entry.postings)

        if abs(total_debits - total_credits) > 0.001:
            raise ValueError(
                f"Double-entry balancing error: Total Debits ({total_debits:.2f}) != Total Credits ({total_credits:.2f})"
            )

        entry_id = f"je_{uuid.uuid4().hex[:14]}"
        now = time.time()
        created_postings: List[PostingRecord] = []

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO journal_entries (id, entry_date, description, entry_type, status, source_ref, idempotency_key, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    entry_id,
                    entry.entry_date,
                    entry.description,
                    entry.entry_type.value,
                    entry.status.value,
                    entry.source_ref,
                    entry.idempotency_key,
                    now,
                ),
            )

            for p in entry.postings:
                pid = f"pst_{uuid.uuid4().hex[:14]}"
                # Calculate dual currencies
                if p.currency.upper() == "INR":
                    inr_amt = round(max(p.debit_amount, p.credit_amount), 2)
                    fx = p.fx_rate if p.fx_rate > 0 else DEFAULT_USD_INR_FX
                    usd_amt = round(inr_amt / fx, 2)
                else:
                    usd_amt = round(max(p.debit_amount, p.credit_amount), 2)
                    fx = p.fx_rate if p.fx_rate > 0 else DEFAULT_USD_INR_FX
                    inr_amt = round(usd_amt * fx, 2)

                cursor.execute(
                    """
                    INSERT INTO postings (id, entry_id, account_id, debit_amount, credit_amount, currency, fx_rate, usd_amount, inr_amount, memo)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        pid,
                        entry_id,
                        p.account_id,
                        round(p.debit_amount, 2),
                        round(p.credit_amount, 2),
                        p.currency,
                        p.fx_rate,
                        usd_amt,
                        inr_amt,
                        p.memo,
                    ),
                )
                created_postings.append(
                    PostingRecord(
                        id=pid,
                        entry_id=entry_id,
                        account_id=p.account_id,
                        debit_amount=p.debit_amount,
                        credit_amount=p.credit_amount,
                        currency=p.currency,
                        fx_rate=p.fx_rate,
                        usd_amount=usd_amt,
                        inr_amount=inr_amt,
                        memo=p.memo,
                    )
                )

            # Audit Log
            cursor.execute(
                """
                INSERT INTO audit_log (id, entity_type, entity_id, action, actor, new_value_json, timestamp)
                VALUES (?, 'journal_entry', ?, 'POST', 'ocean', ?, ?);
                """,
                (
                    f"aud_{uuid.uuid4().hex[:12]}",
                    entry_id,
                    json.dumps({"description": entry.description, "total_debits": total_debits, "postings_count": len(entry.postings)}),
                    now,
                ),
            )

        return JournalEntryRecord(
            id=entry_id,
            entry_date=entry.entry_date,
            description=entry.description,
            entry_type=entry.entry_type,
            status=entry.status,
            source_ref=entry.source_ref,
            idempotency_key=entry.idempotency_key,
            created_at=now,
            postings=created_postings,
        )

    def get_journal_entry_by_idempotency(self, idempotency_key: str) -> Optional[JournalEntryRecord]:
        """Check for existing journal entry by idempotency key."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM journal_entries WHERE idempotency_key = ?;", (idempotency_key,))
            row = cursor.fetchone()
            if not row:
                return None
            return self.get_journal_entry(row["id"])

    def get_journal_entry(self, entry_id: str) -> Optional[JournalEntryRecord]:
        """Fetch journal entry with all attached postings."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM journal_entries WHERE id = ?;", (entry_id,))
            entry_row = cursor.fetchone()
            if not entry_row:
                return None

            cursor.execute("SELECT * FROM postings WHERE entry_id = ?;", (entry_id,))
            postings = []
            for prow in cursor.fetchall():
                postings.append(
                    PostingRecord(
                        id=prow["id"],
                        entry_id=prow["entry_id"],
                        account_id=prow["account_id"],
                        debit_amount=prow["debit_amount"],
                        credit_amount=prow["credit_amount"],
                        currency=prow["currency"],
                        fx_rate=prow["fx_rate"],
                        usd_amount=prow["usd_amount"],
                        inr_amount=prow["inr_amount"],
                        memo=prow["memo"],
                    )
                )

            return JournalEntryRecord(
                id=entry_row["id"],
                entry_date=entry_row["entry_date"],
                description=entry_row["description"],
                entry_type=JournalEntryTypeEnum(entry_row["entry_type"]),
                status=JournalEntryStatusEnum(entry_row["status"]),
                source_ref=entry_row["source_ref"],
                idempotency_key=entry_row["idempotency_key"],
                created_at=entry_row["created_at"],
                postings=postings,
            )

    def void_journal_entry(self, entry_id: str, reason: str = "") -> bool:
        """Mark a journal entry as VOIDED, excluding its postings from balance views."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM journal_entries WHERE id = ?;", (entry_id,))
            row = cursor.fetchone()
            if not row or row["status"] == "VOIDED":
                return False

            now = time.time()
            cursor.execute("UPDATE journal_entries SET status = 'VOIDED' WHERE id = ?;", (entry_id,))
            cursor.execute(
                """
                INSERT INTO audit_log (id, entity_type, entity_id, action, actor, old_value_json, new_value_json, reason, timestamp)
                VALUES (?, 'journal_entry', ?, 'VOID', 'ocean', ?, ?, ?, ?);
                """,
                (
                    f"aud_{uuid.uuid4().hex[:12]}",
                    entry_id,
                    json.dumps({"status": row["status"]}),
                    json.dumps({"status": "VOIDED"}),
                    reason,
                    now,
                ),
            )
            return True

    # -------------------------------------------------------------------------
    # Net Worth & Analytics
    # -------------------------------------------------------------------------

    def get_net_worth(self) -> Dict[str, Any]:
        """Compute live net worth: Total Liquid/Invested Assets minus Liabilities."""
        accounts = self.get_all_accounts()
        total_assets_usd = 0.0
        total_liabilities_usd = 0.0
        asset_breakdown = {}
        liability_breakdown = {}

        for acc in accounts:
            bal = acc.calculated_balance
            atype = acc.type.value

            if atype.startswith("ASSET_"):
                total_assets_usd += bal
                asset_breakdown[acc.name] = bal
            elif atype.startswith("LIABILITY_"):
                total_liabilities_usd += bal
                liability_breakdown[acc.name] = bal

        net_worth_usd = total_assets_usd - total_liabilities_usd
        return {
            "net_worth_usd": round(net_worth_usd, 2),
            "net_worth_inr": round(net_worth_usd * DEFAULT_USD_INR_FX, 2),
            "total_assets_usd": round(total_assets_usd, 2),
            "total_liabilities_usd": round(total_liabilities_usd, 2),
            "asset_breakdown": asset_breakdown,
            "liability_breakdown": liability_breakdown,
        }

    def reconcile_account_balance(
        self, account_id_or_name: str, target_balance: float, notes: str = ""
    ) -> JournalEntryRecord:
        """Reconcile an account to match real-world statement balance with balancing adjustment entry."""
        acc = self.get_account(account_id_or_name)
        if not acc:
            raise ValueError(f"Account '{account_id_or_name}' not found.")

        current = acc.calculated_balance
        delta = round(target_balance - current, 2)
        if abs(delta) < 0.01:
            logger.info("Account %s already matches target balance %f", acc.name, target_balance)
            # Create a zero-dollar confirmation adjustment
            delta = 0.0

        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        equity_acc = self.get_account("acc_equity_opening")
        equity_id = equity_acc.id if equity_acc else "acc_equity_opening"

        postings = []
        is_asset = acc.type.value.startswith("ASSET_")

        if delta > 0:
            if is_asset:
                postings = [
                    PostingCreate(account_id=acc.id, debit_amount=delta, credit_amount=0.0, memo=f"Reconciliation increase: {notes}"),
                    PostingCreate(account_id=equity_id, debit_amount=0.0, credit_amount=delta, memo="Balancing equity"),
                ]
            else:  # Liability increase
                postings = [
                    PostingCreate(account_id=equity_id, debit_amount=delta, credit_amount=0.0, memo="Balancing equity"),
                    PostingCreate(account_id=acc.id, debit_amount=0.0, credit_amount=delta, memo=f"Reconciliation increase: {notes}"),
                ]
        elif delta < 0:
            abs_delta = abs(delta)
            if is_asset:
                postings = [
                    PostingCreate(account_id=equity_id, debit_amount=abs_delta, credit_amount=0.0, memo="Balancing equity"),
                    PostingCreate(account_id=acc.id, debit_amount=0.0, credit_amount=abs_delta, memo=f"Reconciliation decrease: {notes}"),
                ]
            else:  # Liability decrease
                postings = [
                    PostingCreate(account_id=acc.id, debit_amount=abs_delta, credit_amount=0.0, memo=f"Reconciliation decrease: {notes}"),
                    PostingCreate(account_id=equity_id, debit_amount=0.0, credit_amount=abs_delta, memo="Balancing equity"),
                ]
        else:
            postings = [
                PostingCreate(account_id=acc.id, debit_amount=0.0, credit_amount=0.0, memo="Zero reconciliation"),
                PostingCreate(account_id=equity_id, debit_amount=0.0, credit_amount=0.0, memo="Zero reconciliation"),
            ]

        entry = JournalEntryCreate(
            entry_date=today_str,
            description=f"Account Reconciliation: {acc.name} to ${target_balance:.2f}",
            entry_type=JournalEntryTypeEnum.ADJUSTMENT,
            status=JournalEntryStatusEnum.POSTED,
            postings=postings,
        )
        return self.post_journal_entry(entry)
