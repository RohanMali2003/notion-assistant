"""Finances 2.0: Prioritized Proactive Financial Advisor & Habit Memory."""

import json
import math
import sqlite3
import time
import uuid
from typing import Any, Dict, List, Optional

from app.finance.budget_service import BudgetService
from app.finance.credit_service import CreditCardService
from app.finance.forecast_service import ForecastService
from app.finance.ledger import DEFAULT_DB_PATH, FinanceLedgerEngine
from app.finance.models import AdvisoryInsight, AdvisorySeverityEnum, BurnStatusEnum

HABIT_DECAY_HALF_LIFE_DAYS = 90.0
HABIT_LAMBDA = math.log(2) / (HABIT_DECAY_HALF_LIFE_DAYS * 86400.0)


class AdvisoryService:
    """Proactive financial advisor engine with habit memory and severity-prioritized insights."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None, db_path: str = DEFAULT_DB_PATH):
        self.ledger = ledger or FinanceLedgerEngine(db_path)
        self.db_path = db_path
        self.credit_service = CreditCardService(self.ledger)
        self.budget_service = BudgetService(self.ledger, db_path)
        self.forecast_service = ForecastService(self.ledger, db_path)

    def record_habit(self, habit_key: str, description: str, details: Optional[Dict[str, Any]] = None) -> None:
        """Record or reinforce a financial habit with exponential temporal decay."""
        now = time.time()
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM financial_habits WHERE habit_key = ?;", (habit_key,))
        row = cursor.fetchone()

        if row:
            old_weight = float(row["weight"])
            dt = max(0.0, now - float(row["last_observed_at"]))
            new_weight = (old_weight * math.exp(-HABIT_LAMBDA * dt)) + 1.0
            cursor.execute(
                """
                UPDATE financial_habits
                SET weight = ?, last_observed_at = ?, description = ?, details_json = ?
                WHERE habit_key = ?;
                """,
                (new_weight, now, description, json.dumps(details or {}), habit_key),
            )
        else:
            hid = f"hbt_{uuid.uuid4().hex[:12]}"
            cursor.execute(
                """
                INSERT INTO financial_habits (id, habit_key, description, weight, last_observed_at, details_json)
                VALUES (?, ?, ?, 1.0, ?, ?);
                """,
                (hid, habit_key, description, now, json.dumps(details or {})),
            )
        conn.commit()
        conn.close()

    def detect_spending_anomaly(
        self, merchant: str, amount_usd: float, category: str
    ) -> Optional[AdvisoryInsight]:
        """Detect statistically anomalous outlays compared to user habit baselines."""
        # Exempt expected high-ticket categories
        if any(exempt in category.lower() for exempt in ("housing", "rent", "tuition", "wire", "remittance")):
            return None

        # Query median transaction for this category
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT p.usd_amount
            FROM postings p
            JOIN journal_entries j ON p.entry_id = j.id
            JOIN accounts a ON p.account_id = a.id
            WHERE j.status = 'POSTED'
              AND a.type = 'EXPENSE'
              AND (a.name LIKE ? OR j.description LIKE ?)
            ORDER BY p.usd_amount ASC;
            """,
            (f"%{category}%", f"%{category}%"),
        )
        amounts = [float(r[0]) for r in cursor.fetchall()]
        conn.close()

        if len(amounts) >= 3:
            median_amt = amounts[len(amounts) // 2]
            if amount_usd > (median_amt * 3.5) and amount_usd >= 60.0:
                return AdvisoryInsight(
                    severity=AdvisorySeverityEnum.HIGH,
                    title="High Outlay Anomaly Detected",
                    message=(
                        f"⚠️ *Unusual Outlay:* ${amount_usd:,.2f} at *{merchant}* is "
                        f"{round(amount_usd / max(1.0, median_amt), 1)}x higher than your "
                        f"typical {category} outlay (median: ${median_amt:,.2f})."
                    ),
                    action_suggestion="Please confirm if this was an intentional capital/bulk purchase.",
                    explanation={"median_usd": median_amt, "multiplier": round(amount_usd / max(1.0, median_amt), 1)},
                )
        return None

    def generate_prioritized_advisories(self, max_items: int = 2) -> List[AdvisoryInsight]:
        """Generate severity-ranked proactive advice (CRITICAL > HIGH > MEDIUM > FYI)."""
        insights: List[AdvisoryInsight] = []

        # 1. Cash Flow Crunch Check (CRITICAL)
        forecast = self.forecast_service.simulate_cash_flow(horizon_days=30)
        if forecast.is_cash_crunch_risk:
            insights.append(
                AdvisoryInsight(
                    severity=AdvisorySeverityEnum.CRITICAL,
                    title="Cash Flow Low Balance Alert",
                    message=(
                        f"🚨 *Cash Flow Risk:* Your liquid balance is projected to reach "
                        f"*${forecast.minimum_projected_cash:,.2f}* on *{forecast.minimum_cash_date}* "
                        f"before your next scheduled income deposit."
                    ),
                    action_suggestion="Consider deferring non-essential discretionary purchases.",
                    explanation=forecast.explanation,
                )
            )

        # 2. Credit Card Utilization Warnings (HIGH)
        cc_alerts = self.credit_service.generate_credit_advisory_alerts()
        for alert in cc_alerts:
            insights.append(
                AdvisoryInsight(
                    severity=AdvisorySeverityEnum.HIGH,
                    title=alert["title"],
                    message=alert["message"],
                    action_suggestion=f"Make a payment of ${alert.get('recommended_payment_to_reach_threshold', 0):,.2f}.",
                )
            )

        # 3. Category Budget Overrun Pacing (MEDIUM)
        budgets = self.budget_service.get_all_budgets_status()
        for b in budgets:
            if b.burn_status in (BurnStatusEnum.WARNING, BurnStatusEnum.OVER_BUDGET):
                insights.append(
                    AdvisoryInsight(
                        severity=AdvisorySeverityEnum.MEDIUM,
                        title=f"Budget Burn Warning: {b.category}",
                        message=(
                            f"📊 *{b.category}:* Spent *${b.spent_usd:,.2f}* of *${b.monthly_limit_usd:,.2f}* limit. "
                            f"At current pace, projected month-end spend is *${b.projected_month_end_usd:,.2f}* "
                            f"(${b.remaining_usd:,.2f} remaining, {b.days_left_in_month} days left)."
                        ),
                        action_suggestion="Adjust daily pacing to stay under monthly budget envelope.",
                        explanation={"spent": b.spent_usd, "limit": b.monthly_limit_usd, "projected": b.projected_month_end_usd},
                    )
                )

        # 4. Sort strictly by Severity rank
        severity_order = {
            AdvisorySeverityEnum.CRITICAL: 0,
            AdvisorySeverityEnum.HIGH: 1,
            AdvisorySeverityEnum.MEDIUM: 2,
            AdvisorySeverityEnum.FYI: 3,
        }
        insights.sort(key=lambda x: severity_order.get(x.severity, 99))
        return insights[:max_items]
