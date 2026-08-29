"""Finances 2.0: Dedicated Financial Query & Analytics Layer."""

import re
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.finance.ledger import DEFAULT_DB_PATH, FinanceLedgerEngine
from app.finance.forecast_service import ForecastService


class FinancialQueryService:
    """Natural-language and structured financial query engine over SQLite double-entry ledger."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None, db_path: str = DEFAULT_DB_PATH):
        self.ledger = ledger or FinanceLedgerEngine(db_path)
        self.db_path = db_path
        self.forecast_service = ForecastService(self.ledger, db_path)

    def query_spending_by_merchant(self, merchant_name: str, year: Optional[int] = None) -> Dict[str, Any]:
        """Aggregate total spending, frequency, and transaction history for a specific merchant."""
        year_filter = f"{year}%" if year else "%"
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT j.entry_date, j.description, p.usd_amount, p.inr_amount, p.currency
            FROM postings p
            JOIN journal_entries j ON p.entry_id = j.id
            JOIN accounts a ON p.account_id = a.id
            WHERE j.status = 'POSTED'
              AND a.type = 'EXPENSE'
              AND LOWER(j.description) LIKE ?
              AND j.entry_date LIKE ?
            ORDER BY j.entry_date DESC;
            """,
            (f"%{merchant_name.lower()}%", year_filter),
        )
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()

        total_usd = sum(r["usd_amount"] for r in rows)
        avg_usd = total_usd / len(rows) if rows else 0.0

        return {
            "merchant": merchant_name,
            "total_spent_usd": round(total_usd, 2),
            "transaction_count": len(rows),
            "average_transaction_usd": round(avg_usd, 2),
            "transactions": rows[:15],
        }

    def query_expenses_above_threshold(self, threshold_usd: float = 100.0, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve largest expenditures exceeding threshold dollar amount."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT j.id, j.entry_date, j.description, p.usd_amount, p.inr_amount, a.name AS expense_account
            FROM postings p
            JOIN journal_entries j ON p.entry_id = j.id
            JOIN accounts a ON p.account_id = a.id
            WHERE j.status = 'POSTED'
              AND a.type = 'EXPENSE'
              AND p.usd_amount >= ?
            ORDER BY p.usd_amount DESC
            LIMIT ?;
            """,
            (threshold_usd, limit),
        )
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows

    def query_category_comparison(self, category: str, period1: str, period2: str) -> Dict[str, Any]:
        """Compare spending in a category between two months (e.g. '2026-08' vs '2026-07')."""
        spend1 = self._get_category_spending_in_period(category, period1)
        spend2 = self._get_category_spending_in_period(category, period2)
        diff = round(spend1 - spend2, 2)
        pct_change = round((diff / spend2) * 100.0, 1) if spend2 > 0 else (100.0 if spend1 > 0 else 0.0)

        return {
            "category": category,
            "period_1": period1,
            "spend_1_usd": round(spend1, 2),
            "period_2": period2,
            "spend_2_usd": round(spend2, 2),
            "difference_usd": diff,
            "percentage_change": pct_change,
        }

    def explain_runway_dynamics(self) -> Dict[str, Any]:
        """Explain step-by-step why the liquid runway is at its current projection."""
        forecast = self.forecast_service.simulate_cash_flow(horizon_days=30)
        expl = forecast.explanation

        return {
            "runway_days": forecast.runway_days,
            "starting_liquid_cash": expl.get("starting_liquid_cash"),
            "lowest_projected_cash": expl.get("lowest_projected_cash"),
            "lowest_cash_date": expl.get("lowest_cash_date"),
            "monthly_fixed_obligations": expl.get("total_fixed_obligations"),
            "daily_discretionary_burn": expl.get("daily_discretionary_baseline"),
            "is_cash_crunch_risk": forecast.is_cash_crunch_risk,
            "summary_text": (
                f"Your liquid runway is projected at *{forecast.runway_days} days*. "
                f"Starting from *${expl.get('starting_liquid_cash', 0):,.2f}* liquid cash, "
                f"factoring *${expl.get('total_fixed_obligations', 0):,.2f}* in recurring bills "
                f"and an estimated discretionary pace of *${expl.get('daily_discretionary_baseline', 0):,.2f}/day*."
            ),
        }

    def query(self, query_text: str) -> Dict[str, Any]:
        """Alias for execute_natural_query."""
        return self.execute_natural_query(query_text)

    def execute_natural_query(self, query_text: str) -> Dict[str, Any]:
        """Route conversational financial questions to appropriate analytical queries."""
        q = query_text.lower().strip()

        # 1. Runway explainability query
        if any(k in q for k in ("why is my runway", "explain runway", "runway status", "how long will my money last")):
            res = self.explain_runway_dynamics()
            return {"type": "RUNWAY_EXPLANATION", "data": res, "reply_text": f"🧭 *Runway Intelligence:*\n{res['summary_text']}"}

        # 2. Large expense filter: "show expenses above 100", "expenses over $50"
        thresh_match = re.search(r"(?:above|over|exceeding|greater than|>)\s*\$?(\d+)", q)
        if thresh_match and any(k in q for k in ("expense", "spend", "cost", "outlay")):
            amt = float(thresh_match.group(1))
            items = self.query_expenses_above_threshold(amt)
            lines = [f"🔍 *Expenses Exceeding ${amt:,.2f}:*"]
            for it in items[:10]:
                lines.append(f"• {it['entry_date']}: *{it['description']}* — ${it['usd_amount']:,.2f} USD")
            if not items:
                lines.append("• No transactions found above this threshold.")
            return {"type": "THRESHOLD_QUERY", "data": items, "reply_text": "\n".join(lines)}

        # 3. Merchant spending: "how much at costco", "spend at trader joe's"
        m_match = re.search(r"(?:at|from|on)\s+([a-zA-Z0-9\s\'&\-]+)", q)
        if m_match and any(k in q for k in ("spent", "spend", "cost", "total", "how much")):
            merchant = m_match.group(1).strip()
            # Clean common trailing words
            merchant = re.sub(r"\s+(?:this year|this month|lately|recently|all time)$", "", merchant)
            m_res = self.query_spending_by_merchant(merchant)
            return {
                "type": "MERCHANT_QUERY",
                "data": m_res,
                "reply_text": (
                    f"🛒 *Merchant Overview: {m_res['merchant']}*\n"
                    f"• Total Spent: *${m_res['total_spent_usd']:,.2f} USD* ({m_res['transaction_count']} transactions)\n"
                    f"• Average Outlay: *${m_res['average_transaction_usd']:,.2f} USD*"
                ),
            }

        # 4. Net worth query
        if any(k in q for k in ("net worth", "total balance", "assets vs liabilities", "all accounts")):
            nw = self.ledger.get_net_worth()
            lines = [
                f"💎 *Net Worth Overview:*",
                f"• Total Net Worth: *${nw['net_worth_usd']:,.2f} USD* (₹{nw['net_worth_inr']:,.2f} INR)",
                f"• Liquid / Invested Assets: *${nw['total_assets_usd']:,.2f} USD*",
                f"• Liabilities & Credit Cards: *${nw['total_liabilities_usd']:,.2f} USD*",
            ]
            return {"type": "NET_WORTH_QUERY", "data": nw, "reply_text": "\n".join(lines)}

        # Default summary
        return {
            "type": "GENERAL_SUMMARY",
            "reply_text": "💡 Ask me specific questions like: *'How much did I spend at Costco?'*, *'Show expenses over $100'*, *'Explain my runway'*, or *'What is my net worth?'*.",
        }

    def _get_category_spending_in_period(self, category: str, period_str: str) -> float:
        """Helper to get total category spending in given period."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT COALESCE(SUM(p.usd_amount), 0.0)
            FROM postings p
            JOIN journal_entries j ON p.entry_id = j.id
            JOIN accounts a ON p.account_id = a.id
            WHERE j.status = 'POSTED'
              AND a.type = 'EXPENSE'
              AND j.entry_date LIKE ?
              AND (a.name LIKE ? OR j.description LIKE ?);
            """,
            (f"{period_str}%", f"%{category}%", f"%{category}%"),
        )
        val = float(cursor.fetchone()[0])
        conn.close()
        return val
