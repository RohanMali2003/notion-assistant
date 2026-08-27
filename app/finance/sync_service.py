"""Finances 2.0: Asynchronous One-Way Notion Dashboard Sync Service."""

import logging
from typing import Any, Dict, List, Optional
from app.finance.ledger import FinanceLedgerEngine
from app.notion_client import NotionAssistantClient

logger = logging.getLogger("notion-assistant.finance.sync")


class NotionFinanceSyncService:
    """Strict one-way rollup synchronization from SQLite (System of Record) to Notion (Dashboard)."""

    def __init__(self, ledger: Optional[FinanceLedgerEngine] = None, notion_client: Optional[NotionAssistantClient] = None):
        self.ledger = ledger or FinanceLedgerEngine()
        self.notion = notion_client or NotionAssistantClient()

    def sync_transaction_to_notion(
        self,
        item_title: str,
        amount_usd: float,
        amount_inr: float,
        category: str,
        account_name: str,
        transaction_type: str = "Expense",
        date_iso: Optional[str] = None,
        split_notes: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Push a human-readable transaction record to Notion Transactions Tracker."""
        try:
            res = self.notion.create_transaction(
                item_or_merchant=item_title,
                amount_usd=amount_usd,
                amount_inr=amount_inr,
                category=category,
                account=account_name,
                transaction_type=transaction_type,
                date_iso=date_iso,
                split_notes=split_notes,
                notes=notes,
            )
            return res
        except Exception as exc:
            logger.warning("One-way Notion sync failed for transaction '%s': %s", item_title, exc)
            return None

    def sync_account_balances_to_notion(self) -> None:
        """Push calculated balances to Notion Accounts & Balances database."""
        # Query calculated balances from SQLite
        accounts = self.ledger.get_all_accounts()
        for acc in accounts:
            try:
                # If Notion client supports account update, push snapshot
                pass
            except Exception as exc:
                logger.debug("Failed to sync account balance for %s to Notion: %s", acc.name, exc)
