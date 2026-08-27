"""Finances 2.0: Simplified Roommate Debt Settlement Engine."""

from collections import defaultdict
from typing import Any, Dict, List, Tuple
from app.finance.models import DebtEdge, RoommateSettlementPlan


class DebtEngine:
    """Multi-party IOU debt simplification using greedy debtor-creditor matching."""

    @staticmethod
    def simplify_debts(raw_expenses: List[Dict[str, Any]]) -> RoommateSettlementPlan:
        """Calculate net balances and generate simplified settlement transactions."""
        net_balances: Dict[str, float] = defaultdict(float)
        raw_debts_count = 0

        # 1. Calculate net balances from all shared split transactions
        for exp in raw_expenses:
            payer = exp.get("payer", "You")
            participants = exp.get("participants", [payer])
            total_amount = float(exp.get("amount_usd", 0.0))
            if not participants or total_amount <= 0:
                continue

            share = round(total_amount / len(participants), 2)
            # Payer is credited the amount they covered for others
            for person in participants:
                if person != payer:
                    net_balances[payer] += share
                    net_balances[person] -= share
                    raw_debts_count += 1

        # 2. Separate into Creditors (net > 0) and Debtors (net < 0)
        creditors: List[List[Any]] = []  # [person, amount]
        debtors: List[List[Any]] = []

        for person, net in net_balances.items():
            net_rounded = round(net, 2)
            if net_rounded > 0.01:
                creditors.append([person, net_rounded])
            elif net_rounded < -0.01:
                debtors.append([person, -net_rounded])  # positive debt amount

        # 3. Greedily match largest debtor with largest creditor
        simplified_transactions: List[DebtEdge] = []

        while debtors and creditors:
            debtors.sort(key=lambda x: x[1], reverse=True)
            creditors.sort(key=lambda x: x[1], reverse=True)

            debtor_name, debt_amt = debtors[0]
            creditor_name, credit_amt = creditors[0]

            settled_amount = round(min(debt_amt, credit_amt), 2)
            simplified_transactions.append(
                DebtEdge(
                    debtor=debtor_name,
                    creditor=creditor_name,
                    amount_usd=settled_amount,
                )
            )

            debtors[0][1] = round(debt_amt - settled_amount, 2)
            creditors[0][1] = round(credit_amt - settled_amount, 2)

            if debtors[0][1] < 0.01:
                debtors.pop(0)
            if creditors[0][1] < 0.01:
                creditors.pop(0)

        clean_net = {k: round(v, 2) for k, v in net_balances.items()}
        return RoommateSettlementPlan(
            net_balances=clean_net,
            simplified_transactions=simplified_transactions,
            raw_debts_count=raw_debts_count,
            simplified_debts_count=len(simplified_transactions),
        )
