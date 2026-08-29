"""Atomic finance capabilities adhering strictly to the pure tool contract:
Input -> Validation -> Mutation -> Domain Event -> Result.
"""

from typing import Any, Dict, Optional

from app.core.event_bus import DomainEvent
from app.repositories.finance_repository import FinanceRepository, SQLiteFinanceRepository
from app.tools.registry import capability_registry


def _get_default_finance_repo() -> FinanceRepository:
    return SQLiteFinanceRepository()


def _get_event_bus():
    from app.bootstrap import container
    return container.event_bus


@capability_registry.register(
    name="calculate_runway",
    group="finance",
    description="Calculate active liquid capital, monthly cash burn rate, and runway in months and days.",
)
def calculate_runway(
    repository: Optional[FinanceRepository] = None,
) -> Dict[str, Any]:
    """Calculate cash runway metrics."""
    repo = repository or _get_default_finance_repo()
    metrics = repo.calculate_runway()
    return metrics.model_dump()


@capability_registry.register(
    name="get_balance_sheet",
    group="finance",
    description="Retrieve compounding balance sheet with assets, liabilities, and net worth.",
)
def get_balance_sheet(
    repository: Optional[FinanceRepository] = None,
) -> Dict[str, Any]:
    """Retrieve full balance sheet."""
    repo = repository or _get_default_finance_repo()
    report = repo.get_balance_sheet()
    return report.model_dump()


@capability_registry.register(
    name="log_expense",
    group="finance",
    description="Log a financial expense or cash transaction with amount, category, and description.",
)
def log_expense(
    amount: float,
    category: str,
    description: str,
    currency: str = "USD",
    destination: Optional[str] = None,
    repository: Optional[FinanceRepository] = None,
) -> Dict[str, Any]:
    """Log an expense transaction and emit FINANCIAL_ENTRY_LOGGED."""
    if amount <= 0:
        raise ValueError(f"Expense amount must be positive, got {amount}")

    repo = repository or _get_default_finance_repo()
    res = repo.log_expense(
        amount=amount,
        category=category,
        description=description,
        currency=currency,
        destination=destination,
    )

    bus = _get_event_bus()
    if bus:
        bus.publish(
            DomainEvent(
                event_type="FINANCIAL_ENTRY_LOGGED",
                aggregate_id=category,
                aggregate_type="finance",
                payload={
                    "amount": amount,
                    "currency": currency,
                    "category": category,
                    "description": description,
                    "destination": destination,
                },
            )
        )

    return res


@capability_registry.register(
    name="query_ledger",
    group="finance",
    description="Query ledger entries and historical transactions.",
)
def query_ledger(
    query: str,
    repository: Optional[FinanceRepository] = None,
) -> Dict[str, Any]:
    """Query financial ledger."""
    repo = repository or _get_default_finance_repo()
    return repo.query_ledger(query)
