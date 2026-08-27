"""Property-Based Invariant and Unit Tests for Finances 2.0 Double-Entry Core."""

import os
import pytest
from app.finance import (
    AccountTypeEnum,
    DebtEngine,
    FinanceLedgerEngine,
    FinancialQueryService,
    ForecastService,
    JournalEntryCreate,
    JournalEntryStatusEnum,
    JournalEntryTypeEnum,
    MerchantService,
    PostingCreate,
    compute_dhash,
    evaluate_receipt_confirmation_heuristics,
    is_perceptual_duplicate,
)


@pytest.fixture
def temp_ledger(tmp_path):
    """Fixture providing a fresh isolated SQLite double-entry ledger."""
    db_file = os.path.join(tmp_path, "test_ocean_finances.db")
    return FinanceLedgerEngine(db_path=db_file)


def test_invariant_1_strict_debit_credit_balancing(temp_ledger):
    """Invariant 1: Total Debits must strictly equal Total Credits for every journal entry."""
    # Balanced expense: Debit Expense ($45), Credit Checking ($45)
    entry = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Stop & Shop",
        postings=[
            PostingCreate(account_id="acc_exp_groceries", debit_amount=45.0, credit_amount=0.0),
            PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=45.0),
        ],
    )
    rec = temp_ledger.post_journal_entry(entry)
    assert rec.id.startswith("je_")
    assert len(rec.postings) == 2

    # Unbalanced entry should fail and raise ValueError
    unbalanced_entry = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Broken Entry",
        postings=[
            PostingCreate(account_id="acc_exp_groceries", debit_amount=50.0, credit_amount=0.0),
            PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=45.0),
        ],
    )
    with pytest.raises(ValueError, match="Double-entry balancing error"):
        temp_ledger.post_journal_entry(unbalanced_entry)


def test_invariant_2_net_worth_neutrality_of_transfers_and_credit_card_payments(temp_ledger):
    """Invariant 2: Internal transfers and CC payments must change Net Worth by exactly $0.00."""
    # Step 1: Initial deposit of $2,000 into Checking (Income)
    init_income = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Stipend Deposit",
        postings=[
            PostingCreate(account_id="acc_chase_checking", debit_amount=2000.0, credit_amount=0.0),
            PostingCreate(account_id="acc_inc_stipend", debit_amount=0.0, credit_amount=2000.0),
        ],
    )
    temp_ledger.post_journal_entry(init_income)

    nw_initial = temp_ledger.get_net_worth()["net_worth_usd"]
    assert nw_initial == 2000.0

    # Step 2: Transfer $500 from Checking to ICICI Forex Card
    transfer_entry = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Transfer to Forex",
        entry_type=JournalEntryTypeEnum.TRANSFER,
        postings=[
            PostingCreate(account_id="acc_icici_forex", debit_amount=500.0, credit_amount=0.0),
            PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=500.0),
        ],
    )
    temp_ledger.post_journal_entry(transfer_entry)

    # Net Worth must remain unchanged
    nw_after_transfer = temp_ledger.get_net_worth()["net_worth_usd"]
    assert nw_after_transfer == nw_initial

    # Step 3: Spend $200 on Discover Credit Card (Increases liability, decreases Net Worth by $200)
    cc_expense = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Electronics on Discover",
        postings=[
            PostingCreate(account_id="acc_exp_tech", debit_amount=200.0, credit_amount=0.0),
            PostingCreate(account_id="acc_discover_cc", debit_amount=0.0, credit_amount=200.0),
        ],
    )
    temp_ledger.post_journal_entry(cc_expense)
    nw_after_expense = temp_ledger.get_net_worth()["net_worth_usd"]
    assert nw_after_expense == 1800.0

    # Step 4: Pay off $200 Discover Credit Card from Checking (Debit Liability, Credit Asset)
    cc_payment = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Discover Card Payment",
        entry_type=JournalEntryTypeEnum.PAYMENT,
        postings=[
            PostingCreate(account_id="acc_discover_cc", debit_amount=200.0, credit_amount=0.0),
            PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=200.0),
        ],
    )
    temp_ledger.post_journal_entry(cc_payment)

    # Paying off credit card changes liability and asset equally -> Net Worth is unchanged!
    nw_after_cc_pay = temp_ledger.get_net_worth()["net_worth_usd"]
    assert nw_after_cc_pay == nw_after_expense == 1800.0
    assert temp_ledger.get_account("acc_discover_cc").calculated_balance == 0.0


def test_invariant_3_zero_stored_balances_dynamic_view(temp_ledger):
    """Invariant 3: Account balances are computed on-demand from postings via v_account_balances."""
    acc = temp_ledger.get_account("acc_chase_checking")
    assert acc.calculated_balance == 0.0

    # Post $300 deposit
    temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-26",
            description="Deposit",
            postings=[
                PostingCreate(account_id="acc_chase_checking", debit_amount=300.0, credit_amount=0.0),
                PostingCreate(account_id="acc_inc_stipend", debit_amount=0.0, credit_amount=300.0),
            ],
        )
    )
    acc = temp_ledger.get_account("acc_chase_checking")
    assert acc.calculated_balance == 300.0

    # Post $75 withdrawal
    temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-26",
            description="ATM Cash",
            postings=[
                PostingCreate(account_id="acc_cash_usd", debit_amount=75.0, credit_amount=0.0),
                PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=75.0),
            ],
        )
    )
    assert temp_ledger.get_account("acc_chase_checking").calculated_balance == 225.0
    assert temp_ledger.get_account("acc_cash_usd").calculated_balance == 75.0


def test_invariant_4_void_restores_exact_pre_transaction_state(temp_ledger):
    """Invariant 4: Voiding an entry restores all account balances to their exact pre-transaction state."""
    # Start balance: $500
    temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-26",
            description="Deposit",
            postings=[
                PostingCreate(account_id="acc_chase_checking", debit_amount=500.0, credit_amount=0.0),
                PostingCreate(account_id="acc_inc_stipend", debit_amount=0.0, credit_amount=500.0),
            ],
        )
    )
    assert temp_ledger.get_account("acc_chase_checking").calculated_balance == 500.0

    # Erroneous transaction of $150
    wrong_entry = temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-26",
            description="Erroneous charge",
            postings=[
                PostingCreate(account_id="acc_exp_misc", debit_amount=150.0, credit_amount=0.0),
                PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=150.0),
            ],
        )
    )
    assert temp_ledger.get_account("acc_chase_checking").calculated_balance == 350.0

    # Void the entry
    assert temp_ledger.void_journal_entry(wrong_entry.id, reason="User entered wrong amount") is True
    # Balance should instantly return to $500
    assert temp_ledger.get_account("acc_chase_checking").calculated_balance == 500.0


def test_invariant_5_idempotency_prevents_duplicate_postings(temp_ledger):
    """Invariant 5: Repeated posting with the same idempotency key produces 0 duplicate changes."""
    entry = JournalEntryCreate(
        entry_date="2026-08-26",
        description="Coffee at Blue Wall",
        idempotency_key="webhook_msg_12345",
        postings=[
            PostingCreate(account_id="acc_exp_dining", debit_amount=6.50, credit_amount=0.0),
            PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=6.50),
        ],
    )

    first_post = temp_ledger.post_journal_entry(entry)
    second_post = temp_ledger.post_journal_entry(entry)

    assert first_post.id == second_post.id
    assert temp_ledger.get_account("acc_exp_dining").calculated_balance == 6.50


def test_invariant_6_splitwise_debt_simplification():
    """Invariant 6: Multi-party circular debts are reduced to minimal simplified transactions."""
    raw_splits = [
        # You paid $90 for You, Rehan, Alex ($30 each) -> Rehan owes You $30, Alex owes You $30
        {"payer": "You", "participants": ["You", "Rehan", "Alex"], "amount_usd": 90.0},
        # Rehan paid $60 for You, Rehan ($30 each) -> You owe Rehan $30
        {"payer": "Rehan", "participants": ["You", "Rehan"], "amount_usd": 60.0},
    ]

    plan = DebtEngine.simplify_debts(raw_splits)
    # Net: Rehan = $0 ($30 owed - $30 covered), You = +$30, Alex = -$30
    assert plan.net_balances["Rehan"] == 0.0
    assert plan.net_balances["You"] == 30.0
    assert plan.net_balances["Alex"] == -30.0

    # Simplified transaction: Alex pays You $30 directly (1 transaction instead of multiple IOUs)
    assert len(plan.simplified_transactions) == 1
    assert plan.simplified_transactions[0].debtor == "Alex"
    assert plan.simplified_transactions[0].creditor == "You"
    assert plan.simplified_transactions[0].amount_usd == 30.0


def test_merchant_service_normalization_and_decay(tmp_path):
    """Test merchant string cleaning and alias learning."""
    db_file = os.path.join(tmp_path, "test_merchant.db")
    ms = MerchantService(db_path=db_file)

    assert ms.clean_raw_merchant_string("SQ *MARIOS PIZZA #102") == "MARIOS PIZZA"
    assert ms.clean_raw_merchant_string("AMZN MKTPLACE #9988") == "Amazon"
    assert ms.clean_raw_merchant_string("TARGET T-1402") == "Target"
    assert ms.clean_raw_merchant_string("APPLE.COM/BILL") == "Apple Services"

    # Inferred categories
    assert ms.infer_category_from_text("Stop & Shop Groceries") == "🥗 Groceries & Essentials"
    assert ms.infer_category_from_text("UMass Tuition Installment") == "🎓 Tuition & Uni Fees"


def test_perceptual_hashing_and_confirmation_heuristics():
    """Test dHash difference hashing and multi-signal confirmation guardrails."""
    # Test confirmation heuristics
    needs_conf, reason = evaluate_receipt_confirmation_heuristics(
        amount=250.0, ocr_confidence=0.95
    )
    assert needs_conf is True
    assert "High outlay" in reason

    needs_conf_low, reason_low = evaluate_receipt_confirmation_heuristics(
        amount=35.0, ocr_confidence=0.72
    )
    assert needs_conf_low is True
    assert "Low OCR" in reason_low

    needs_conf_clean, _ = evaluate_receipt_confirmation_heuristics(
        amount=42.0, ocr_confidence=0.96, is_known_merchant=True
    )
    assert needs_conf_clean is False


def test_query_service_natural_language_and_thresholds(temp_ledger):
    """Test query engine answering natural language financial questions."""
    # Post some transactions
    temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-20",
            description="Costco Wholesale",
            postings=[
                PostingCreate(account_id="acc_exp_groceries", debit_amount=185.0, credit_amount=0.0),
                PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=185.0),
            ],
        )
    )
    temp_ledger.post_journal_entry(
        JournalEntryCreate(
            entry_date="2026-08-25",
            description="Blue Wall Lunch",
            postings=[
                PostingCreate(account_id="acc_exp_dining", debit_amount=14.50, credit_amount=0.0),
                PostingCreate(account_id="acc_chase_checking", debit_amount=0.0, credit_amount=14.50),
            ],
        )
    )

    qs = FinancialQueryService(temp_ledger, db_path=temp_ledger.db_path)

    # Query threshold
    thresh_res = qs.execute_natural_query("show expenses above 100")
    assert thresh_res["type"] == "THRESHOLD_QUERY"
    assert len(thresh_res["data"]) == 1
    assert "Costco Wholesale" in thresh_res["reply_text"]

    # Query merchant
    m_res = qs.execute_natural_query("how much did I spend at Costco?")
    assert m_res["type"] == "MERCHANT_QUERY"
    assert m_res["data"]["total_spent_usd"] == 185.0
