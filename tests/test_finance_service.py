"""Unit and Integration Tests for Finances Operating System Service."""

from unittest.mock import MagicMock, patch
import pytest

from app.finance_service import (
    DEFAULT_FX_RATE,
    convert_currency,
    execute_finance_action,
    handle_split_settlement,
    infer_merchant_category,
    log_expense,
    log_income,
    log_transfer,
    query_spending_summary,
    query_upcoming_bills,
)
from app.module_handlers import FinancesHandler, handler_registry
from app.parsers import classify_module_stage1, parse_finances_stage2
from app.schemas import (
    ExpenseCategoryEnum,
    FinanceActionAnalysis,
    FinanceSplitRecord,
    ModuleEnum,
)


def test_convert_currency():
    # USD to INR with default FX rate (87.0)
    assert convert_currency(10.0, from_currency="USD", to_currency="INR") == 870.0

    # INR to USD
    assert convert_currency(870.0, from_currency="INR", to_currency="USD") == 10.0

    # Same currency
    assert convert_currency(50.0, from_currency="USD", to_currency="USD") == 50.0

    # Custom FX rate
    assert convert_currency(100.0, from_currency="USD", to_currency="INR", fx_rate=90.0) == 9000.0
    assert convert_currency(9000.0, from_currency="INR", to_currency="USD", fx_rate=90.0) == 100.0


def test_infer_merchant_category():
    assert infer_merchant_category("Stop & Shop Groceries") == ExpenseCategoryEnum.GROCERIES.value
    assert infer_merchant_category("Trader Joe's") == ExpenseCategoryEnum.GROCERIES.value
    assert infer_merchant_category("Target Supermarket") == ExpenseCategoryEnum.GROCERIES.value

    assert infer_merchant_category("Blue Wall Lunch") == ExpenseCategoryEnum.FOOD_DINING.value
    assert infer_merchant_category("Berkshire Dining Hall") == ExpenseCategoryEnum.FOOD_DINING.value
    assert infer_merchant_category("Chipotle Mexican Grill") == ExpenseCategoryEnum.FOOD_DINING.value
    assert infer_merchant_category("Starbucks Coffee") == ExpenseCategoryEnum.FOOD_DINING.value

    assert infer_merchant_category("Amherst Apartment Rent") == ExpenseCategoryEnum.HOUSING.value
    assert infer_merchant_category("Housing Security Deposit") == ExpenseCategoryEnum.HOUSING.value

    assert infer_merchant_category("Fall '26 Tuition Installment") == ExpenseCategoryEnum.TUITION_FEES.value
    assert infer_merchant_category("Bursar Bill") == ExpenseCategoryEnum.TUITION_FEES.value

    assert infer_merchant_category("Apple MacBook M3") == ExpenseCategoryEnum.TECH.value
    assert infer_merchant_category("Best Buy Monitor") == ExpenseCategoryEnum.TECH.value

    assert infer_merchant_category("PVTA Bus Pass") == ExpenseCategoryEnum.TRANSPORT.value
    assert infer_merchant_category("Lyft to Airport") == ExpenseCategoryEnum.TRANSPORT.value

    assert infer_merchant_category("Mint Mobile 3-Month Plan") == ExpenseCategoryEnum.SUBSCRIPTIONS.value
    assert infer_merchant_category("Eversource Electric Bill") == ExpenseCategoryEnum.SUBSCRIPTIONS.value
    assert infer_merchant_category("ChatGPT Plus Subscription") == ExpenseCategoryEnum.SUBSCRIPTIONS.value

    assert infer_merchant_category("CICS Graduate RA Stipend") == ExpenseCategoryEnum.INCOME.value
    assert infer_merchant_category("India to US Wire Remittance") == ExpenseCategoryEnum.TRANSFER_WIRE.value
    assert infer_merchant_category("Random item 12345") == ExpenseCategoryEnum.MISCELLANEOUS.value


def test_log_expense_basic():
    mock_notion = MagicMock()
    mock_notion.transactions_db_id = "test_tx_db"
    mock_notion.create_transaction.return_value = {
        "id": "page-1234",
        "url": "https://www.notion.so/page1234",
    }

    result = log_expense(
        item_or_merchant="Stop & Shop",
        amount=45.50,
        currency="USD",
        category="🥗 Groceries & Essentials",
        account="Chase Checking",
        date_iso="2026-08-26",
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert result["item"] == "Stop & Shop"
    assert result["amount_usd"] == 45.50
    assert result["amount_inr"] == round(45.50 * DEFAULT_FX_RATE, 2)
    assert result["category"] == "🥗 Groceries & Essentials"
    assert result["account"] == "Chase Checking"
    assert "page_url" in result
    assert "💸 *Expense Logged: Stop & Shop*" in result["reply_text"]
    assert "$45.50 USD" in result["reply_text"]
    mock_notion.create_transaction.assert_called_once()


def test_log_expense_inr():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "page-5678"}

    result = log_expense(
        item_or_merchant="Pre-departure Medicines",
        amount=4350.0,
        currency="INR",
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert result["amount_inr"] == 4350.0
    assert result["amount_usd"] == round(4350.0 / DEFAULT_FX_RATE, 2)
    assert "₹4,350.00 INR" in result["reply_text"]


def test_log_expense_with_split():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "page-9999"}

    split_rec = FinanceSplitRecord(
        is_split=True,
        split_with=["Rehan", "Alex"],
        total_people=3,
        their_share_each=30.0,
        notes="Rehan will pay via Zelle",
    )

    result = log_expense(
        item_or_merchant="Costco Wholesale Groceries",
        amount=90.0,
        currency="USD",
        split_details=split_rec,
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert "Split 3-ways with Rehan, Alex ($30.00 each)" in result["split_notes"]
    assert "Rehan will pay via Zelle" in result["split_notes"]
    assert "👥 *Split:*" in result["reply_text"]


def test_log_income():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "inc-111", "url": "https://www.notion.so/inc111"}

    result = log_income(
        source="CICS Fellowship Stipend",
        amount=1200.0,
        currency="USD",
        account="Chase Checking",
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert result["amount_usd"] == 1200.0
    assert "💵 *Income Logged: CICS Fellowship Stipend*" in result["reply_text"]
    assert "+$1,200.00 USD" in result["reply_text"]


def test_log_transfer():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "txf-222", "url": "https://www.notion.so/txf222"}

    result = log_transfer(
        source_account="ICICI Bank India",
        destination_account="Chase US Checking",
        amount=2000.0,
        currency="USD",
        fx_rate=87.5,
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert result["amount_usd"] == 2000.0
    assert result["amount_inr"] == round(2000.0 * 87.5, 2)
    assert "🔄 *Transfer / Remittance Logged*" in result["reply_text"]
    assert "ICICI Bank India  ➔  📥 *To:* Chase US Checking" in result["reply_text"]


def test_handle_split_settlement():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "set-333"}

    result = handle_split_settlement(
        roommate_name="Rehan",
        amount=30.0,
        currency="USD",
        notion_client=mock_notion,
    )

    assert result["status"] == "ok"
    assert result["roommate"] == "Rehan"
    assert result["amount_usd"] == 30.0
    assert "🤝 *Roommate Split Settled: Rehan*" in result["reply_text"]


def test_query_spending_summary():
    mock_notion = MagicMock()
    mock_notion.query_transactions.return_value = [
        {
            "properties": {
                "Amount USD": {"number": 45.0},
                "Category": {"select": {"name": "🥗 Groceries & Essentials"}},
                "Transaction Type": {"select": {"name": "Expense"}},
            }
        },
        {
            "properties": {
                "Amount USD": {"number": 15.0},
                "Category": {"select": {"name": "☕ Food & Dining"}},
                "Transaction Type": {"select": {"name": "Expense"}},
            }
        },
        {
            "properties": {
                "Amount USD": {"number": 500.0},
                "Category": {"select": {"name": "💵 Income & Stipend"}},
                "Transaction Type": {"select": {"name": "Income"}},
            }
        },
    ]

    summary = query_spending_summary(period="this_month", notion_client=mock_notion)

    assert summary["status"] == "ok"
    assert summary["total_spent_usd"] == 60.0
    assert summary["transaction_count"] == 2
    assert "🥗 Groceries & Essentials" in summary["category_totals"]
    assert summary["category_totals"]["🥗 Groceries & Essentials"] == 45.0
    assert "☕ Food & Dining" in summary["category_totals"]
    assert "📊 *Finances Summary:" in summary["reply_text"]
    assert "$60.00 USD" in summary["reply_text"]


def test_query_upcoming_bills():
    mock_notion = MagicMock()
    mock_notion.query_subscriptions.return_value = [
        {
            "properties": {
                "Cost USD": {"number": 15.0},
                "Billing Frequency": {"select": {"name": "Monthly"}},
                "Billing Day": {"number": 1},
                "Payment Method": {"select": {"name": "Chase Total Checking"}},
            },
            "Name": "Mint Mobile",
        },
        {
            "properties": {
                "Cost USD": {"number": 700.0},
                "Billing Frequency": {"select": {"name": "Monthly"}},
                "Billing Day": {"number": 1},
                "Payment Method": {"select": {"name": "Chase Total Checking"}},
            },
            "Name": "Apartment Rent",
        },
    ]

    bills = query_upcoming_bills(notion_client=mock_notion)
    assert bills["status"] == "ok"
    assert bills["total_monthly_usd"] == 715.0
    assert "Estimated Monthly Fixed Total:" in bills["reply_text"]


def test_execute_finance_action_router():
    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "act-1"}

    analysis = FinanceActionAnalysis(
        action="LOG_EXPENSE",
        item_or_merchant="Blue Wall",
        amount=14.25,
        currency="USD",
        category="☕ Food & Dining",
        account="Chase Checking",
    )

    res = execute_finance_action(analysis, notion_client=mock_notion)
    assert res["status"] == "ok"
    assert res["item"] == "Blue Wall"
    assert res["amount_usd"] == 14.25


def test_finances_handler_execution():
    import asyncio
    handler = handler_registry.get("FINANCES")
    assert handler is not None
    assert isinstance(handler, FinancesHandler)
    assert handler.module_name == "FINANCES"

    mock_notion = MagicMock()
    mock_notion.create_transaction.return_value = {"id": "h-1"}

    analysis = FinanceActionAnalysis(
        action="LOG_EXPENSE",
        item_or_merchant="Target",
        amount=28.0,
        currency="USD",
    )

    async def _mock_threadpool(fn, *args, **kwargs):
        return fn(*args, **kwargs)

    with patch("app.finance_service.execute_finance_action") as mock_exec, \
         patch("app.module_handlers.conversation_memory") as mock_mem, \
         patch("app.module_handlers.run_in_threadpool", side_effect=_mock_threadpool):
        mock_exec.return_value = {
            "status": "ok",
            "reply_text": "💸 *Expense Logged: Target*\n• Amount: *$28.00 USD*",
        }
        reply = asyncio.run(
            handler.execute(
                parsed_result=analysis,
                text="spent $28 at target",
                notion_client=mock_notion,
                sender_id="test_user",
            )
        )

    assert "💸 *Expense Logged: Target*" in reply
    assert "$28.00 USD" in reply


def test_stage1_and_stage2_finances_classification():
    from app.schemas import ModuleClassification
    # Test Stage 2 parsing with mock
    with patch("app.parsers.generate_structured") as mock_gen, patch("app.ai.generate_structured") as mock_ai:
        mock_gen.return_value = FinanceActionAnalysis(
            action="LOG_EXPENSE",
            item_or_merchant="Trader Joe's",
            amount=35.0,
            currency="USD",
            category="🥗 Groceries & Essentials",
        )
        mock_ai.return_value = mock_gen.return_value
        parsed = parse_finances_stage2("spent $35 at Trader Joe's")
        assert parsed.action == "LOG_EXPENSE"
        assert parsed.item_or_merchant == "Trader Joe's"
        assert parsed.amount == 35.0

        # Test Stage 1 classification with mock
        mock_gen.return_value = ModuleClassification(module="FINANCES", raw_text="spent $15 at blue wall")
        mock_ai.return_value = mock_gen.return_value
        s1 = classify_module_stage1("spent $15 at blue wall")
        assert s1.module == "FINANCES"

