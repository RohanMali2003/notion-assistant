"""Finances 2.0: Active Envelope Budgeting & Burn-Pacing Overlay."""

import calendar
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.finance.ledger import DEFAULT_DB_PATH, FinanceLedgerEngine
from app.finance.models import BudgetCreate, BudgetStatus, BurnStatusEnum


class BudgetService:
    """Envelope budgeting overlay with dynamic pace and month-end burn forecasting."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None, db_path: str = DEFAULT_DB_PATH):
        self.ledger = ledger or FinanceLedgerEngine(db_path)
        self.db_path = db_path

    def set_budget(self, budget: BudgetCreate) -> Dict[str, Any]:
        """Create or update a monthly category budget envelope."""
        now = datetime.now(timezone.utc)
        m_str = budget.month_str or now.strftime("%Y-%m")
        bid = f"bg_{uuid.uuid4().hex[:12]}"
        now_ts = time.time()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO budgets (id, category, monthly_limit_usd, month_str, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(category, month_str) DO UPDATE SET
                monthly_limit_usd = excluded.monthly_limit_usd,
                notes = excluded.notes;
            """,
            (bid, budget.category, budget.monthly_limit_usd, m_str, budget.notes, now_ts),
        )
        conn.commit()
        conn.close()

        return {
            "status": "ok",
            "category": budget.category,
            "monthly_limit_usd": budget.monthly_limit_usd,
            "month": m_str,
        }

    def get_budget_status(self, category: str, month_str: Optional[str] = None) -> Optional[BudgetStatus]:
        """Calculate live pace, remaining dollars, and projected month-end burn."""
        now = datetime.now(timezone.utc)
        m_str = month_str or now.strftime("%Y-%m")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM budgets WHERE category = ? AND month_str = ?;", (category, m_str))
        b_row = cursor.fetchone()
        conn.close()

        if not b_row:
            return None

        limit = float(b_row["monthly_limit_usd"])
        year, month = map(int, m_str.split("-"))
        _, total_days = calendar.monthrange(year, month)
        current_day = now.day if (now.year == year and now.month == month) else total_days

        # Query total spending for this category in this month
        spent_usd = self._get_category_spending_in_month(category, m_str)
        remaining = max(0.0, limit - spent_usd)

        expected_pace = (limit / total_days) * current_day
        projected_end = (spent_usd / max(1, current_day)) * total_days

        if spent_usd > limit:
            burn_status = BurnStatusEnum.OVER_BUDGET
        elif spent_usd > (expected_pace * 1.15):
            burn_status = BurnStatusEnum.WARNING
        else:
            burn_status = BurnStatusEnum.ON_PACE

        return BudgetStatus(
            category=category,
            monthly_limit_usd=round(limit, 2),
            spent_usd=round(spent_usd, 2),
            remaining_usd=round(remaining, 2),
            expected_pace_usd=round(expected_pace, 2),
            burn_status=burn_status,
            projected_month_end_usd=round(projected_end, 2),
            days_left_in_month=max(0, total_days - current_day),
        )

    def get_all_budgets_status(self, month_str: Optional[str] = None) -> List[BudgetStatus]:
        """Fetch pacing and burn analysis across all defined category budgets."""
        now = datetime.now(timezone.utc)
        m_str = month_str or now.strftime("%Y-%m")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM budgets WHERE month_str = ?;", (m_str,))
        cats = [r["category"] for r in cursor.fetchall()]
        conn.close()

        results = []
        for cat in cats:
            status = self.get_budget_status(cat, m_str)
            if status:
                results.append(status)
        return results

    def _get_category_spending_in_month(self, category: str, month_str: str) -> float:
        """Sum posted debit amounts for expense accounts matching category in given month."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT COALESCE(SUM(p.usd_amount), 0.0) AS total_spent
            FROM postings p
            JOIN journal_entries j ON p.entry_id = j.id
            JOIN accounts a ON p.account_id = a.id
            WHERE j.status = 'POSTED'
              AND j.entry_date LIKE ?
              AND a.type = 'EXPENSE'
              AND (a.name LIKE ? OR j.description LIKE ?);
            """,
            (f"{month_str}%", f"%{category}%", f"%{category}%"),
        )
        total = float(cursor.fetchone()[0])
        conn.close()
        return total
