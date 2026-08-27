"""Finances 2.0: Core Pydantic & Data Models for Double-Entry Accounting."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AccountTypeEnum(str, Enum):
    # Asset Accounts (Normal Balance: Debit)
    ASSET_CASH = "ASSET_CASH"
    ASSET_CHECKING = "ASSET_CHECKING"
    ASSET_SAVINGS = "ASSET_SAVINGS"
    ASSET_HYSA = "ASSET_HYSA"
    ASSET_FOREX = "ASSET_FOREX"
    ASSET_BROKERAGE = "ASSET_BROKERAGE"
    ASSET_CRYPTO = "ASSET_CRYPTO"
    ASSET_RETIREMENT = "ASSET_RETIREMENT"

    # Liability Accounts (Normal Balance: Credit)
    LIABILITY_CREDIT_CARD = "LIABILITY_CREDIT_CARD"
    LIABILITY_LOAN = "LIABILITY_LOAN"
    LIABILITY_IOU = "LIABILITY_IOU"

    # Equity Accounts (Normal Balance: Credit)
    EQUITY = "EQUITY"

    # Income Accounts (Normal Balance: Credit)
    INCOME = "INCOME"

    # Expense Accounts (Normal Balance: Debit)
    EXPENSE = "EXPENSE"


class JournalEntryTypeEnum(str, Enum):
    TRANSACTION = "TRANSACTION"
    TRANSFER = "TRANSFER"
    PAYMENT = "PAYMENT"
    SPLIT = "SPLIT"
    ADJUSTMENT = "ADJUSTMENT"
    REVERSAL = "REVERSAL"


class JournalEntryStatusEnum(str, Enum):
    PENDING = "PENDING"
    POSTED = "POSTED"
    VOIDED = "VOIDED"
    REVERSED = "REVERSED"


class PostingDirection(str, Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"


class AdvisorySeverityEnum(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    FYI = "FYI"


class BurnStatusEnum(str, Enum):
    ON_PACE = "ON_PACE"
    WARNING = "WARNING"
    OVER_BUDGET = "OVER_BUDGET"


# -----------------------------------------------------------------------------
# Posting & Journal Models
# -----------------------------------------------------------------------------

class PostingCreate(BaseModel):
    account_id: str
    debit_amount: float = Field(default=0.0, ge=0.0)
    credit_amount: float = Field(default=0.0, ge=0.0)
    currency: str = "USD"
    fx_rate: float = 1.0
    memo: Optional[str] = None


class PostingRecord(BaseModel):
    id: str
    entry_id: str
    account_id: str
    debit_amount: float
    credit_amount: float
    currency: str
    fx_rate: float
    usd_amount: float
    inr_amount: float
    memo: Optional[str] = None


class JournalEntryCreate(BaseModel):
    entry_date: str  # YYYY-MM-DD
    description: str
    entry_type: JournalEntryTypeEnum = JournalEntryTypeEnum.TRANSACTION
    status: JournalEntryStatusEnum = JournalEntryStatusEnum.POSTED
    source_ref: Optional[str] = None
    idempotency_key: Optional[str] = None
    postings: List[PostingCreate]


class JournalEntryRecord(BaseModel):
    id: str
    entry_date: str
    description: str
    entry_type: JournalEntryTypeEnum
    status: JournalEntryStatusEnum
    source_ref: Optional[str] = None
    idempotency_key: Optional[str] = None
    created_at: float
    postings: List[PostingRecord] = Field(default_factory=list)


# -----------------------------------------------------------------------------
# Account Models (Zero Stored Balances)
# -----------------------------------------------------------------------------

class AccountCreate(BaseModel):
    id: Optional[str] = None
    name: str
    type: AccountTypeEnum
    currency: str = "USD"
    institution: Optional[str] = None
    credit_limit: Optional[float] = None
    statement_day: Optional[int] = None
    due_day: Optional[int] = None
    apr: Optional[float] = None
    notes: Optional[str] = None


class AccountRecord(BaseModel):
    id: str
    name: str
    type: AccountTypeEnum
    currency: str
    institution: Optional[str] = None
    credit_limit: Optional[float] = None
    statement_day: Optional[int] = None
    due_day: Optional[int] = None
    apr: Optional[float] = None
    notes: Optional[str] = None
    status: str = "ACTIVE"
    created_at: float
    calculated_balance: float = 0.0


# -----------------------------------------------------------------------------
# Budget & Planning Models (Overlays)
# -----------------------------------------------------------------------------

class BudgetCreate(BaseModel):
    category: str
    monthly_limit_usd: float = Field(gt=0.0)
    month_str: Optional[str] = None  # YYYY-MM, defaults to current month
    notes: Optional[str] = None


class BudgetStatus(BaseModel):
    category: str
    monthly_limit_usd: float
    spent_usd: float
    remaining_usd: float
    expected_pace_usd: float
    burn_status: BurnStatusEnum
    projected_month_end_usd: float
    days_left_in_month: int


# -----------------------------------------------------------------------------
# Financial Goal & Sinking Fund Models
# -----------------------------------------------------------------------------

class FinancialGoalCreate(BaseModel):
    name: str
    target_amount_usd: float = Field(gt=0.0)
    target_date: Optional[str] = None  # YYYY-MM-DD
    category: Optional[str] = None
    notes: Optional[str] = None


class FinancialGoalRecord(BaseModel):
    id: str
    name: str
    target_amount_usd: float
    current_amount_usd: float
    target_date: Optional[str] = None
    category: Optional[str] = None
    status: str = "IN_PROGRESS"
    monthly_contribution_needed: float = 0.0
    created_at: float


# -----------------------------------------------------------------------------
# Credit Card Lifecycle Models
# -----------------------------------------------------------------------------

class CreditCardMetrics(BaseModel):
    account_id: str
    account_name: str
    current_balance: float
    credit_limit: float
    available_credit: float
    utilization_pct: float
    statement_day: Optional[int] = None
    due_day: Optional[int] = None
    is_utilization_warning: bool = False
    recommended_payment_to_reach_threshold: float = 0.0


# -----------------------------------------------------------------------------
# Debt & Split Models
# -----------------------------------------------------------------------------

class DebtEdge(BaseModel):
    debtor: str
    creditor: str
    amount_usd: float


class RoommateSettlementPlan(BaseModel):
    net_balances: Dict[str, float]
    simplified_transactions: List[DebtEdge]
    raw_debts_count: int
    simplified_debts_count: int


# -----------------------------------------------------------------------------
# Cash Flow Simulation & Forecast Models
# -----------------------------------------------------------------------------

class SimulatedCashEvent(BaseModel):
    event_date: str
    description: str
    amount_usd: float  # Positive = Inflow, Negative = Outflow
    category: str
    running_balance: float


class CashFlowForecast(BaseModel):
    starting_liquid_cash: float
    projected_days: int
    daily_timeline: List[SimulatedCashEvent]
    minimum_projected_cash: float
    minimum_cash_date: str
    projected_month_end_cash: float
    runway_days: int
    is_cash_crunch_risk: bool
    explanation: Dict[str, Any]


# -----------------------------------------------------------------------------
# Proactive Advisory Models
# -----------------------------------------------------------------------------

class AdvisoryInsight(BaseModel):
    severity: AdvisorySeverityEnum
    title: str
    message: str
    action_suggestion: Optional[str] = None
    explanation: Optional[Dict[str, Any]] = None
    timestamp: float = Field(default_factory=lambda: datetime.now(timezone.utc).timestamp())
