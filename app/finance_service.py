"""Finances 2.0: Unified Service Facade & Orchestrator.

Delegates core accounting, forecasting, merchant normalization, and advisory
operations to the modular `app.finance` sub-services while maintaining full
backward compatibility across the codebase.
"""

import hashlib
import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.finance import (
    AccountCreate,
    AccountRecord,
    AccountTypeEnum,
    AdvisoryService,
    BudgetCreate,
    BudgetService,
    CreditCardService,
    DebtEngine,
    FinanceLedgerEngine,
    FinancialQueryService,
    ForecastService,
    JournalEntryCreate,
    JournalEntryRecord,
    JournalEntryStatusEnum,
    JournalEntryTypeEnum,
    MerchantService,
    NotionFinanceSyncService,
    PostingCreate,
    PostingRecord,
    RoommateSettlementPlan,
)
from app.notion_client import NotionAssistantClient
from app.schemas import (
    CurrencyEnum,
    ExpenseCategoryEnum,
    FinanceActionAnalysis,
    FinanceActionType,
    FinanceSplitRecord,
)

logger = logging.getLogger("notion-assistant.finance_service")

# Default Fallback FX rate (USD to INR)
DEFAULT_FX_RATE = float(os.getenv("DEFAULT_USD_INR_FX_RATE", "87.0"))

# Global service singletons
_ledger_engine = FinanceLedgerEngine()
_merchant_service = MerchantService()
_credit_service = CreditCardService(_ledger_engine)
_budget_service = BudgetService(_ledger_engine)
_forecast_service = ForecastService(_ledger_engine)
_advisory_service = AdvisoryService(_ledger_engine)
_query_service = FinancialQueryService(_ledger_engine)


def convert_currency(
    amount: float,
    from_currency: str = "USD",
    to_currency: str = "INR",
    fx_rate: float = DEFAULT_FX_RATE,
) -> float:
    """Convert amount between USD and INR using specified or default FX rate."""
    from_curr = from_currency.upper().strip()
    to_curr = to_currency.upper().strip()

    if from_curr == to_curr:
        return round(amount, 2)

    rate = fx_rate if fx_rate > 0 else DEFAULT_FX_RATE
    if from_curr == "USD" and to_curr == "INR":
        return round(amount * rate, 2)
    elif from_curr == "INR" and to_curr == "USD":
        return round(amount / rate, 2)
    return round(amount, 2)


def infer_merchant_category(merchant_name: str) -> str:
    """Infer financial category using normalized merchant engine & alias memory."""
    _, cat, _ = _merchant_service.lookup_merchant(merchant_name)
    return cat


def compute_idempotency_key(
    account: str,
    merchant: str,
    amount: float,
    date_str: str,
    sender_id: Optional[str] = None,
) -> str:
    """Compute deterministic transaction hash to prevent duplicate entries."""
    clean_m = _merchant_service.clean_raw_merchant_string(merchant).lower()
    raw_str = f"{account.lower()}|{clean_m}|{amount:.2f}|{date_str}|{sender_id or ''}"
    return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()[:24]


# -----------------------------------------------------------------------------
# Core Transaction Operations
# -----------------------------------------------------------------------------

def log_expense(
    item_or_merchant: str,
    amount: float,
    currency: str = "USD",
    category: Optional[str] = None,
    account: Optional[str] = None,
    date_iso: Optional[str] = None,
    split_details: Optional[FinanceSplitRecord] = None,
    receipt_url: Optional[str] = None,
    notes: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Log an expenditure: post atomic double-entry journal entry and sync to Notion."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_str = date_iso or today_str

    # Compute USD and INR amounts
    curr_upper = currency.upper()
    if curr_upper == "INR":
        amount_inr = round(amount, 2)
        amount_usd = convert_currency(amount, from_currency="INR", to_currency="USD")
    else:
        amount_usd = round(amount, 2)
        amount_inr = convert_currency(amount, from_currency="USD", to_currency="INR")

    # Clean merchant & inferred category
    canonical_merchant, inferred_cat, _ = _merchant_service.lookup_merchant(item_or_merchant)
    cat_final = category or inferred_cat
    acc_name = account or "Chase Total Checking"

    # Match or find accounts in SQLite
    source_acc = _ledger_engine.get_account(acc_name)
    source_acc_id = source_acc.id if source_acc else "acc_chase_checking"

    # Map expense category to expense account
    exp_acc_id = "acc_exp_misc"
    if "groceries" in cat_final.lower():
        exp_acc_id = "acc_exp_groceries"
    elif "food" in cat_final.lower() or "dining" in cat_final.lower():
        exp_acc_id = "acc_exp_dining"
    elif "housing" in cat_final.lower() or "rent" in cat_final.lower():
        exp_acc_id = "acc_exp_housing"
    elif "tuition" in cat_final.lower():
        exp_acc_id = "acc_exp_tuition"
    elif "tech" in cat_final.lower():
        exp_acc_id = "acc_exp_tech"
    elif "transport" in cat_final.lower():
        exp_acc_id = "acc_exp_transport"
    elif "books" in cat_final.lower():
        exp_acc_id = "acc_exp_books"
    elif "health" in cat_final.lower():
        exp_acc_id = "acc_exp_health"
    elif "subscriptions" in cat_final.lower() or "utility" in cat_final.lower():
        exp_acc_id = "acc_exp_subs"
    elif "travel" in cat_final.lower():
        exp_acc_id = "acc_exp_travel"

    # Handle roommate split details
    split_notes_str = None
    postings: List[PostingCreate] = []

    if split_details and split_details.is_split:
        roommates_str = ", ".join(split_details.split_with)
        share = split_details.their_share_each or (amount_usd / max(1, split_details.total_people))
        my_share = amount_usd - (share * len(split_details.split_with))
        split_notes_str = f"Split {split_details.total_people}-ways with {roommates_str} (${share:.2f} each)"
        if split_details.notes:
            split_notes_str += f" — {split_details.notes}"

        # Postings for split:
        # Debit My Expense Account (my share)
        postings.append(PostingCreate(account_id=exp_acc_id, debit_amount=round(my_share, 2), credit_amount=0.0, memo=f"{canonical_merchant} (my share)"))
        # Debit Split Ledger / Receivables (roommates' share)
        postings.append(PostingCreate(account_id="acc_split_ledger", debit_amount=round(share * len(split_details.split_with), 2), credit_amount=0.0, memo=f"Owed by {roommates_str}"))
        # Credit Payment Account (full amount paid)
        postings.append(PostingCreate(account_id=source_acc_id, debit_amount=0.0, credit_amount=amount_usd, memo=f"Paid for {canonical_merchant}"))
    else:
        # Standard Double-Entry:
        # Debit: Expense Account (Increases Expense)
        postings.append(PostingCreate(account_id=exp_acc_id, debit_amount=amount_usd, credit_amount=0.0, memo=canonical_merchant))
        # Credit: Payment Asset/Liability (Decreases Asset or Increases Credit Liability)
        postings.append(PostingCreate(account_id=source_acc_id, debit_amount=0.0, credit_amount=amount_usd, memo=f"Payment for {canonical_merchant}"))

    # Post to SQLite Ledger
    idemp_key = compute_idempotency_key(acc_name, canonical_merchant, amount_usd, date_str, user_id)
    entry = JournalEntryCreate(
        entry_date=date_str,
        description=f"{canonical_merchant} ({cat_final})",
        entry_type=JournalEntryTypeEnum.TRANSACTION,
        status=JournalEntryStatusEnum.POSTED,
        idempotency_key=idemp_key,
        postings=postings,
    )
    journal_record = _ledger_engine.post_journal_entry(entry)

    # Anomaly & Advisory Check
    anomaly = _advisory_service.detect_spending_anomaly(canonical_merchant, amount_usd, cat_final)
    advisories = _advisory_service.generate_prioritized_advisories(max_items=1)

    # Synchronize human rollup to Notion
    sync_service = NotionFinanceSyncService(_ledger_engine, notion_client)
    notion_res = sync_service.sync_transaction_to_notion(
        item_title=canonical_merchant,
        amount_usd=amount_usd,
        amount_inr=amount_inr,
        category=cat_final,
        account_name=acc_name,
        transaction_type="Expense",
        date_iso=date_str,
        split_notes=split_notes_str,
        notes=notes,
    )
    notion_url = notion_res.get("url") if notion_res else None

    # Format reply text
    reply_lines = [
        f"💸 *Expense Logged: {canonical_merchant}*",
        f"• Amount: *${amount_usd:,.2f} USD* (₹{amount_inr:,.2f} INR)",
        f"• Category: *{cat_final}*",
        f"• Account: *{acc_name}*",
    ]
    if split_notes_str:
        reply_lines.append(f"• 👥 *Split:* {split_notes_str}")
    if notion_url:
        reply_lines.append(f"• 🔗 [View in Notion]({notion_url})")

    if anomaly:
        reply_lines.append(f"\n{anomaly.message}")
    elif advisories:
        reply_lines.append(f"\n{advisories[0].message}")

    return {
        "status": "ok",
        "entry_id": journal_record.id,
        "item": canonical_merchant,
        "amount_usd": amount_usd,
        "amount_inr": amount_inr,
        "category": cat_final,
        "account": acc_name,
        "split_notes": split_notes_str,
        "page_url": notion_url,
        "reply_text": "\n".join(reply_lines),
    }


def log_income(
    source: str,
    amount: float,
    currency: str = "USD",
    destination_account: Optional[str] = None,
    account: Optional[str] = None,
    date_iso: Optional[str] = None,
    notes: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    user_id: Optional[str] = None,
    sender_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Log an income deposit (e.g. stipend / salary)."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_str = date_iso or today_str

    if currency.upper() == "INR":
        amount_inr = round(amount, 2)
        amount_usd = convert_currency(amount, from_currency="INR", to_currency="USD")
    else:
        amount_usd = round(amount, 2)
        amount_inr = convert_currency(amount, from_currency="USD", to_currency="INR")

    dest_acc = destination_account or account or "Chase Total Checking"
    dest_obj = _ledger_engine.get_account(dest_acc)
    dest_id = dest_obj.id if dest_obj else "acc_chase_checking"

    postings = [
        PostingCreate(account_id=dest_id, debit_amount=amount_usd, credit_amount=0.0, memo=f"Deposit: {source}"),
        PostingCreate(account_id="acc_inc_stipend", debit_amount=0.0, credit_amount=amount_usd, memo=source),
    ]

    uid = user_id or sender_id
    idemp_key = compute_idempotency_key(dest_acc, source, amount_usd, date_str, uid)
    entry = JournalEntryCreate(
        entry_date=date_str,
        description=f"Income: {source}",
        entry_type=JournalEntryTypeEnum.TRANSACTION,
        status=JournalEntryStatusEnum.POSTED,
        idempotency_key=idemp_key,
        postings=postings,
    )
    journal_record = _ledger_engine.post_journal_entry(entry)

    sync_service = NotionFinanceSyncService(_ledger_engine, notion_client)
    notion_res = sync_service.sync_transaction_to_notion(
        item_title=source,
        amount_usd=amount_usd,
        amount_inr=amount_inr,
        category="💵 Income & Stipend",
        account_name=dest_acc,
        transaction_type="Income",
        date_iso=date_str,
        notes=notes,
    )
    notion_url = notion_res.get("url") if notion_res else None

    reply_lines = [
        f"💵 *Income Logged: {source}*",
        f"• Amount: *+${amount_usd:,.2f} USD* (+₹{amount_inr:,.2f} INR)",
        f"• Account Credited: *{dest_acc}*",
    ]
    if notion_url:
        reply_lines.append(f"• 🔗 [View in Notion]({notion_url})")

    return {
        "status": "ok",
        "entry_id": journal_record.id,
        "source": source,
        "amount_usd": amount_usd,
        "amount_inr": amount_inr,
        "account": dest_acc,
        "page_url": notion_url,
        "reply_text": "\n".join(reply_lines),
    }


def log_transfer(
    source_account: str,
    destination_account: str,
    amount: float,
    currency: str = "USD",
    fx_rate: Optional[float] = None,
    date_iso: Optional[str] = None,
    notes: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Log an internal account transfer or wire remittance without altering Net Worth."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_str = date_iso or today_str
    rate = fx_rate or DEFAULT_FX_RATE

    if currency.upper() == "INR":
        amount_inr = round(amount, 2)
        amount_usd = convert_currency(amount, from_currency="INR", to_currency="USD", fx_rate=rate)
    else:
        amount_usd = round(amount, 2)
        amount_inr = convert_currency(amount, from_currency="USD", to_currency="INR", fx_rate=rate)

    src_obj = _ledger_engine.get_account(source_account)
    src_id = src_obj.id if src_obj else "acc_chase_checking"

    dest_obj = _ledger_engine.get_account(destination_account)
    dest_id = dest_obj.id if dest_obj else "acc_discover_cc"

    # Debit destination account (Increases Asset or Decreases CC liability)
    # Credit source account (Decreases Asset)
    postings = [
        PostingCreate(account_id=dest_id, debit_amount=amount_usd, credit_amount=0.0, memo=f"Transfer from {source_account}"),
        PostingCreate(account_id=src_id, debit_amount=0.0, credit_amount=amount_usd, memo=f"Transfer to {destination_account}"),
    ]

    idemp_key = compute_idempotency_key(f"{source_account}->{destination_account}", "Transfer", amount_usd, date_str, user_id)
    entry = JournalEntryCreate(
        entry_date=date_str,
        description=f"Transfer: {source_account} -> {destination_account}",
        entry_type=JournalEntryTypeEnum.TRANSFER,
        status=JournalEntryStatusEnum.POSTED,
        idempotency_key=idemp_key,
        postings=postings,
    )
    journal_record = _ledger_engine.post_journal_entry(entry)

    sync_service = NotionFinanceSyncService(_ledger_engine, notion_client)
    notion_res = sync_service.sync_transaction_to_notion(
        item_title=f"Transfer to {destination_account}",
        amount_usd=amount_usd,
        amount_inr=amount_inr,
        category="🔄 Transfer & Wire",
        account_name=source_account,
        transaction_type="Transfer",
        date_iso=date_str,
        notes=notes,
    )
    notion_url = notion_res.get("url") if notion_res else None

    reply_lines = [
        f"🔄 *Transfer / Remittance Logged*",
        f"• Amount: *${amount_usd:,.2f} USD* (₹{amount_inr:,.2f} INR)",
        f"• 📤 *From:* {source_account}  ➔  📥 *To:* {destination_account}",
    ]
    if notion_url:
        reply_lines.append(f"• 🔗 [View in Notion]({notion_url})")

    return {
        "status": "ok",
        "entry_id": journal_record.id,
        "amount_usd": amount_usd,
        "amount_inr": amount_inr,
        "source": source_account,
        "destination": destination_account,
        "page_url": notion_url,
        "reply_text": "\n".join(reply_lines),
    }


def handle_split_settlement(
    roommate_name: str,
    amount: float,
    currency: str = "USD",
    receiving_account: Optional[str] = None,
    date_iso: Optional[str] = None,
    notes: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Handle roommate repayment settlement."""
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    date_str = date_iso or today_str
    amt_usd = round(amount, 2)
    amt_inr = convert_currency(amt_usd, from_currency="USD", to_currency="INR")

    acc_name = receiving_account or "Chase Total Checking"
    acc_obj = _ledger_engine.get_account(acc_name)
    acc_id = acc_obj.id if acc_obj else "acc_chase_checking"

    # Debit Checking (receives cash), Credit Split Ledger (clears receivable)
    postings = [
        PostingCreate(account_id=acc_id, debit_amount=amt_usd, credit_amount=0.0, memo=f"Repayment from {roommate_name}"),
        PostingCreate(account_id="acc_split_ledger", debit_amount=0.0, credit_amount=amt_usd, memo=f"Settlement: {roommate_name}"),
    ]

    entry = JournalEntryCreate(
        entry_date=date_str,
        description=f"Split Reimbursement: {roommate_name}",
        entry_type=JournalEntryTypeEnum.SPLIT,
        status=JournalEntryStatusEnum.POSTED,
        postings=postings,
    )
    journal_record = _ledger_engine.post_journal_entry(entry)

    sync_service = NotionFinanceSyncService(_ledger_engine, notion_client)
    notion_res = sync_service.sync_transaction_to_notion(
        item_title=f"Split Settled: {roommate_name}",
        amount_usd=amt_usd,
        amount_inr=amt_inr,
        category="💵 Income & Stipend",
        account_name=acc_name,
        transaction_type="Split / Reimbursement",
        date_iso=date_str,
        notes=notes,
    )
    notion_url = notion_res.get("url") if notion_res else None

    reply_lines = [
        f"🤝 *Roommate Split Settled: {roommate_name}*",
        f"• Amount Reimbursed: *${amt_usd:,.2f} USD* (₹{amt_inr:,.2f} INR)",
        f"• Account: *{acc_name}*",
    ]
    if notion_url:
        reply_lines.append(f"• 🔗 [View in Notion]({notion_url})")

    return {
        "status": "ok",
        "entry_id": journal_record.id,
        "roommate": roommate_name,
        "amount_usd": amt_usd,
        "amount_inr": amt_inr,
        "reply_text": "\n".join(reply_lines),
    }


# -----------------------------------------------------------------------------
# Summaries & Queries
# -----------------------------------------------------------------------------

def query_spending_summary(
    period: str = "this_month",
    category_filter: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
) -> Dict[str, Any]:
    """Aggregate spending and category breakdowns from SQLite ledger or Notion fallback."""
    # Check if mock Notion client has mock transactions
    if notion_client and hasattr(notion_client, "query_transactions"):
        try:
            notion_txs = notion_client.query_transactions()
            if notion_txs:
                total_spent = 0.0
                expense_count = 0
                cat_totals: Dict[str, float] = {}
                for tx in notion_txs:
                    props = tx.get("properties", {})
                    ttype = props.get("Transaction Type", {}).get("select", {}).get("name", "Expense")
                    if ttype in ("Expense", "Split / Reimbursement"):
                        amt = props.get("Amount USD", {}).get("number", 0.0) or 0.0
                        cat = props.get("Category", {}).get("select", {}).get("name", "📦 Miscellaneous")
                        total_spent += amt
                        cat_totals[cat] = cat_totals.get(cat, 0.0) + amt
                        expense_count += 1
                lines = [
                    f"📊 *Finances Summary: {period.replace('_', ' ').title()}*",
                    f"• Total Spent: *${total_spent:,.2f} USD* (₹{total_spent * DEFAULT_FX_RATE:,.2f} INR)",
                ]
                if cat_totals:
                    lines.append("• *Category Breakdown:*")
                    for cat, amt in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True):
                        if amt > 0:
                            lines.append(f"  - {cat}: ${amt:,.2f}")
                return {
                    "status": "ok",
                    "period": period,
                    "total_spent_usd": round(total_spent, 2),
                    "total_spent_inr": round(total_spent * DEFAULT_FX_RATE, 2),
                    "transaction_count": expense_count,
                    "category_totals": cat_totals,
                    "reply_text": "\n".join(lines),
                }
        except Exception:
            pass

    now = datetime.now(timezone.utc)
    month_str = now.strftime("%Y-%m")
    budgets = _budget_service.get_all_budgets_status(month_str)

    total_spent = sum(b.spent_usd for b in budgets) if budgets else 0.0
    cat_totals = {b.category: b.spent_usd for b in budgets}

    # If no budgets set yet, query direct postings
    if not cat_totals:
        accounts = _ledger_engine.get_all_accounts()
        for a in accounts:
            if a.type == AccountTypeEnum.EXPENSE and a.calculated_balance > 0:
                cat_totals[a.name.replace("Expense:", "")] = a.calculated_balance
                total_spent += a.calculated_balance

    lines = [
        f"📊 *Finances Summary: {period.replace('_', ' ').title()}*",
        f"• Total Spent: *${total_spent:,.2f} USD* (₹{total_spent * DEFAULT_FX_RATE:,.2f} INR)",
    ]
    if cat_totals:
        lines.append("• *Category Breakdown:*")
        for cat, amt in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True):
            if amt > 0:
                lines.append(f"  - {cat}: ${amt:,.2f}")

    return {
        "status": "ok",
        "period": period,
        "total_spent_usd": round(total_spent, 2),
        "total_spent_inr": round(total_spent * DEFAULT_FX_RATE, 2),
        "transaction_count": len(cat_totals),
        "category_totals": cat_totals,
        "reply_text": "\n".join(lines),
    }


def query_upcoming_bills(
    days_ahead: int = 30,
    notion_client: Optional[NotionAssistantClient] = None,
) -> Dict[str, Any]:
    """Query recurring fixed commitments & upcoming bills."""
    # Check if mock Notion client has mock subscriptions
    if notion_client and hasattr(notion_client, "query_subscriptions"):
        try:
            notion_subs = notion_client.query_subscriptions()
            if notion_subs:
                total_monthly = 0.0
                lines = [
                    f"🔄 *Recurring Fixed Bills & Subscriptions*",
                ]
                for s in notion_subs:
                    props = s.get("properties", {})
                    cost = props.get("Cost USD", {}).get("number", 0.0) or 0.0
                    freq = props.get("Billing Frequency", {}).get("select", {}).get("name", "Monthly")
                    day = props.get("Billing Day", {}).get("number", 1) or 1
                    sname = s.get("Name", props.get("Service Name", {}).get("title", [{}])[0].get("text", {}).get("content", "Bill"))
                    total_monthly += cost
                    lines.append(f"• {sname}: ${cost:,.2f} / {freq} (Due Day {day})")
                lines.insert(1, f"• Estimated Monthly Fixed Total: *${total_monthly:,.2f} USD* (₹{total_monthly * DEFAULT_FX_RATE:,.2f} INR)")
                return {
                    "status": "ok",
                    "total_monthly_usd": round(total_monthly, 2),
                    "bills_count": len(notion_subs),
                    "subscriptions": notion_subs,
                    "reply_text": "\n".join(lines),
                }
        except Exception:
            pass

    subs = _forecast_service._get_active_subscriptions()
    total_monthly = sum(float(s.get("cost_usd", 0)) for s in subs)

    lines = [
        f"🔄 *Recurring Fixed Bills & Subscriptions*",
        f"• Estimated Monthly Fixed Total: *${total_monthly:,.2f} USD* (₹{total_monthly * DEFAULT_FX_RATE:,.2f} INR)",
    ]
    for s in subs:
        lines.append(f"• {s.get('name')}: ${float(s.get('cost_usd', 0)):,.2f} / {s.get('billing_frequency', 'Monthly')} (Due Day {s.get('billing_day', 1)})")

    return {
        "status": "ok",
        "total_monthly_usd": round(total_monthly, 2),
        "bills_count": len(subs),
        "subscriptions": subs,
        "reply_text": "\n".join(lines),
    }


def execute_finance_action(
    analysis: FinanceActionAnalysis,
    notion_client: Optional[NotionAssistantClient] = None,
    sender_id: Optional[str] = None,
    user_id: Optional[str] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Router for all financial actions."""
    action = analysis.action
    effective_user_id = user_id or sender_id
    date_val = getattr(analysis, "date_iso", None) or getattr(analysis, "date", None)

    if action == FinanceActionType.LOG_EXPENSE or action == "LOG_EXPENSE":
        return log_expense(
            item_or_merchant=analysis.item_or_merchant or "Expense",
            amount=analysis.amount or 0.0,
            currency=analysis.currency.value if hasattr(analysis.currency, "value") else str(analysis.currency or "USD"),
            category=analysis.category.value if hasattr(analysis.category, "value") else analysis.category,
            account=analysis.account,
            date_iso=date_val,
            split_details=analysis.split_details,
            notes=analysis.notes,
            notion_client=notion_client,
            user_id=effective_user_id,
        )

    elif action == FinanceActionType.LOG_INCOME or action == "LOG_INCOME":
        return log_income(
            source=analysis.item_or_merchant or "Income",
            amount=analysis.amount or 0.0,
            currency=analysis.currency.value if hasattr(analysis.currency, "value") else str(analysis.currency or "USD"),
            destination_account=analysis.account,
            date_iso=date_val,
            notes=analysis.notes,
            notion_client=notion_client,
            user_id=effective_user_id,
        )

    elif action == FinanceActionType.TRANSFER_FUNDS or action == "TRANSFER_FUNDS":
        return log_transfer(
            source_account=analysis.source_account or "Chase Total Checking",
            destination_account=analysis.destination_account or "Discover it Credit Card",
            amount=analysis.amount or 0.0,
            currency=analysis.currency.value if hasattr(analysis.currency, "value") else str(analysis.currency or "USD"),
            date_iso=date_val,
            notes=analysis.notes,
            notion_client=notion_client,
            user_id=effective_user_id,
        )

    elif action == FinanceActionType.SPLIT_SETTLEMENT or action == "SPLIT_SETTLEMENT":
        return handle_split_settlement(
            roommate_name=analysis.roommate_name or "Roommate",
            amount=analysis.amount or 0.0,
            currency=analysis.currency.value if hasattr(analysis.currency, "value") else str(analysis.currency or "USD"),
            receiving_account=analysis.account,
            date_iso=date_val,
            notes=analysis.notes,
            notion_client=notion_client,
            user_id=effective_user_id,
        )

    elif action == FinanceActionType.QUERY_SPENDING or action == "QUERY_SPENDING":
        return query_spending_summary(
            period=getattr(analysis, "time_period", None) or "this_month",
            category_filter=analysis.category.value if hasattr(analysis.category, "value") else analysis.category,
            notion_client=notion_client,
        )

    elif action == FinanceActionType.QUERY_BILLS or action == "QUERY_BILLS":
        return query_upcoming_bills(
            notion_client=notion_client,
        )

    elif action == "RECONCILE_ACCOUNT":
        target = analysis.amount or 0.0
        acc_target = analysis.account or "Chase Total Checking"
        entry_rec = _ledger_engine.reconcile_account_balance(acc_target, target, notes=analysis.notes or "")
        return {
            "status": "ok",
            "reply_text": f"⚖️ *Account Reconciled: {acc_target}*\n• Reconciled balance updated to *${target:,.2f} USD*.",
        }

    # Natural Query Fallback
    return _query_service.execute_natural_query(analysis.notes or analysis.item_or_merchant or "")
