"""Finances 2.0: Discrete Event-Driven Cash Flow & Runway Simulator."""

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from app.finance.ledger import DEFAULT_DB_PATH, FinanceLedgerEngine
from app.finance.models import CashFlowForecast, SimulatedCashEvent


class ForecastService:
    """Discrete event-driven cash flow simulation and liquid runway forecasting."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None, db_path: str = DEFAULT_DB_PATH):
        self.ledger = ledger or FinanceLedgerEngine(db_path)
        self.db_path = db_path

    def simulate_cash_flow(self, horizon_days: int = 30) -> CashFlowForecast:
        """Simulate timeline day-by-day with scheduled recurring bills, paydays, and estimated burn."""
        accounts = self.ledger.get_all_accounts()

        # 1. Starting Liquid Cash
        liquid_assets = 0.0
        cc_debt = 0.0
        for acc in accounts:
            bal = acc.calculated_balance
            if acc.type.value in ("ASSET_CHECKING", "ASSET_CASH", "ASSET_FOREX", "ASSET_SAVINGS", "ASSET_HYSA"):
                liquid_assets += bal
            elif acc.type.value == "LIABILITY_CREDIT_CARD":
                cc_debt += max(0.0, bal)

        # Net immediate liquid cash
        starting_cash = round(liquid_assets, 2)

        # 2. Query recurring subscriptions & scheduled bills
        subscriptions = self._get_active_subscriptions()

        # 3. Estimate 60-day discretionary daily burn baseline
        daily_discretionary_burn = self._calculate_daily_discretionary_burn()

        # 4. Generate discrete simulation timeline
        now = datetime.now(timezone.utc)
        timeline: List[SimulatedCashEvent] = []
        running_bal = starting_cash
        min_cash = starting_cash
        min_date_str = now.strftime("%Y-%m-%d")
        runway_day_count = horizon_days
        runway_exhausted = False

        total_income = 0.0
        total_fixed = 0.0
        total_discretionary = 0.0

        for day_offset in range(1, horizon_days + 1):
            sim_date = now + timedelta(days=day_offset)
            sim_date_str = sim_date.strftime("%Y-%m-%d")
            day_of_month = sim_date.day

            # A. Check scheduled income (e.g. stipend on 1st and 15th)
            if day_of_month in (1, 15):
                # Graduate stipend baseline: $1,200 (or $600 bi-weekly)
                income_amt = 1200.0 if day_of_month == 1 else 0.0
                if income_amt > 0:
                    running_bal += income_amt
                    total_income += income_amt
                    timeline.append(
                        SimulatedCashEvent(
                            event_date=sim_date_str,
                            description="Graduate Research/TA Stipend Deposit",
                            amount_usd=income_amt,
                            category="Income",
                            running_balance=round(running_bal, 2),
                        )
                    )

            # B. Check recurring subscription / bill obligations on this day
            for sub in subscriptions:
                if sub.get("billing_day") == day_of_month:
                    cost = float(sub.get("cost_usd", 0.0))
                    if cost > 0:
                        running_bal -= cost
                        total_fixed += cost
                        timeline.append(
                            SimulatedCashEvent(
                                event_date=sim_date_str,
                                description=f"Bill: {sub.get('name')}",
                                amount_usd=-cost,
                                category="Subscriptions",
                                running_balance=round(running_bal, 2),
                            )
                        )

            # C. Variable discretionary spend
            if daily_discretionary_burn > 0:
                running_bal -= daily_discretionary_burn
                total_discretionary += daily_discretionary_burn
                timeline.append(
                    SimulatedCashEvent(
                        event_date=sim_date_str,
                        description="Estimated Daily Discretionary Outlays",
                        amount_usd=-round(daily_discretionary_burn, 2),
                        category="Discretionary",
                        running_balance=round(running_bal, 2),
                    )
                )

            # Track minimum cash point
            if running_bal < min_cash:
                min_cash = running_bal
                min_date_str = sim_date_str

            # Check runway exhaustion
            if running_bal <= 0 and not runway_exhausted:
                runway_day_count = day_offset
                runway_exhausted = True

        month_end_cash = round(running_bal, 2)
        is_crunch = min_cash < 100.0

        explanation = {
            "starting_liquid_cash": starting_cash,
            "simulated_days": horizon_days,
            "total_projected_income": round(total_income, 2),
            "total_fixed_obligations": round(total_fixed, 2),
            "total_discretionary_burn": round(total_discretionary, 2),
            "daily_discretionary_baseline": round(daily_discretionary_burn, 2),
            "lowest_projected_cash": round(min_cash, 2),
            "lowest_cash_date": min_date_str,
            "projected_month_end_cash": month_end_cash,
        }

        return CashFlowForecast(
            starting_liquid_cash=starting_cash,
            projected_days=horizon_days,
            daily_timeline=timeline,
            minimum_projected_cash=round(min_cash, 2),
            minimum_cash_date=min_date_str,
            projected_month_end_cash=month_end_cash,
            runway_days=runway_day_count if runway_exhausted else horizon_days + int(max(0, running_bal / max(1.0, daily_discretionary_burn))),
            is_cash_crunch_risk=is_crunch,
            explanation=explanation,
        )

    def _get_active_subscriptions(self) -> List[Dict[str, Any]]:
        """Query active recurring subscriptions and billing days from SQLite."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subscriptions WHERE status = 'Active';")
            rows = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return rows
        except Exception:
            return []

    def _calculate_daily_discretionary_burn(self) -> float:
        """Compute rolling average daily variable spend over past 60 days."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT COALESCE(SUM(p.usd_amount), 0.0) AS total_variable
                FROM postings p
                JOIN journal_entries j ON p.entry_id = j.id
                JOIN accounts a ON p.account_id = a.id
                WHERE j.status = 'POSTED'
                  AND a.type = 'EXPENSE'
                  AND a.name NOT IN ('Expense:Housing & Rent', 'Expense:Tuition & Uni Fees')
                  AND j.created_at >= ?;
                """,
                (time.time() - (60 * 86400),),
            )
            total = float(cursor.fetchone()[0])
            conn.close()
            # If historical transactions exist, use them; otherwise default student daily variable baseline ($18/day)
            return round(total / 60.0, 2) if total > 50.0 else 18.0
        except Exception:
            return 18.0
