"""Finances 2.0: Credit Card Lifecycle & Utilization Engine."""

from typing import Any, Dict, List, Optional
from app.finance.ledger import FinanceLedgerEngine
from app.finance.models import AccountTypeEnum, CreditCardMetrics


class CreditCardService:
    """Credit Card statement lifecycle, utilization calculations, and debt monitoring."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None):
        self.ledger = ledger or FinanceLedgerEngine()

    def get_credit_card_metrics(self, account_id_or_name: str) -> Optional[CreditCardMetrics]:
        """Compute live utilization, available credit, and threshold alerts for a credit card."""
        acc = self.ledger.get_account(account_id_or_name)
        if not acc or acc.type != AccountTypeEnum.LIABILITY_CREDIT_CARD:
            return None

        bal = max(0.0, acc.calculated_balance)
        limit = acc.credit_limit or 1500.0
        avail = max(0.0, limit - bal)
        util_pct = round((bal / limit) * 100.0, 1) if limit > 0 else 0.0

        is_warning = util_pct > 30.0
        # Recommended payment to get down to safe 28%
        target_balance = limit * 0.28
        recommended_pay = max(0.0, round(bal - target_balance, 2)) if is_warning else 0.0

        return CreditCardMetrics(
            account_id=acc.id,
            account_name=acc.name,
            current_balance=round(bal, 2),
            credit_limit=round(limit, 2),
            available_credit=round(avail, 2),
            utilization_pct=util_pct,
            statement_day=acc.statement_day,
            due_day=acc.due_day,
            is_utilization_warning=is_warning,
            recommended_payment_to_reach_threshold=recommended_pay,
        )

    def get_all_credit_cards_metrics(self) -> List[CreditCardMetrics]:
        """Fetch metrics for all registered credit card accounts."""
        accounts = self.ledger.get_all_accounts()
        results = []
        for acc in accounts:
            if acc.type == AccountTypeEnum.LIABILITY_CREDIT_CARD:
                m = self.get_credit_card_metrics(acc.id)
                if m:
                    results.append(m)
        return results

    def generate_credit_advisory_alerts(self) -> List[Dict[str, Any]]:
        """Generate high-priority credit score preservation alerts."""
        cards = self.get_all_credit_cards_metrics()
        alerts = []
        for card in cards:
            if card.is_utilization_warning:
                alerts.append({
                    "severity": "HIGH",
                    "title": f"Credit Utilization Alert ({card.account_name})",
                    "message": (
                        f"💳 *{card.account_name}* utilization is at *{card.utilization_pct}%* "
                        f"(${card.current_balance:,.2f} / ${card.credit_limit:,.2f}). "
                        f"Recommend paying *${card.recommended_payment_to_reach_threshold:,.2f}* "
                        f"before statement day ({card.statement_day or 'end of month'}) to maintain <30% credit score safety."
                    ),
                    "account_id": card.account_id,
                    "utilization_pct": card.utilization_pct,
                })
        return alerts
