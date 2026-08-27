"""Finances 2.0: Merchant Normalization, Alias Memory & Exponential Decay."""

import math
import re
import sqlite3
import time
from typing import Dict, Optional, Tuple

from app.finance.ledger import DEFAULT_DB_PATH
from app.schemas import ExpenseCategoryEnum


# Common banking prefix regexes
CLEANING_PATTERNS = [
    (r"^(?:SQ\s*\*|TST\s*\*|SP\s*\*|PY\s*\*|PAYPAL\s*\*|VENMO\s*\*|ZELLE\s*\*)\s*", ""),
    (r"^(?:AMZN\s+MKTPLACE|AMAZON\.COM\s*\*|AMAZON\s+RETAIL\s*\*|AMZN\s*\*)\s*", "Amazon "),
    (r"^(?:APPLE\.COM\/BILL|APPLE\s+STORE\s*\*)\s*", "Apple Services"),
    (r"^(?:GOOGLE\s*\*|GOOGLE\s+TEMPORARY\s*\*|GOOGLE\s+SERVICES\s*\*)\s*", "Google Services"),
    (r"^(?:WM\s+SUPERCENTER|WAL-MART\s*\*|WALMART\s+STORE\s*#?)\s*", "Walmart "),
    (r"^(?:TARGET\s+T-?#?\d+|TARGET\s+STORE\s*#?\d+)\s*", "Target"),
    (r"^(?:STOP\s*&\s*SHOP\s*#?\d+|STOP\s+AND\s+SHOP\s*#?\d+)\s*", "Stop & Shop"),
    (r"^(?:TRADER\s+JOE\'?S\s*#?\d+)\s*", "Trader Joe's"),
    (r"^(?:CHIPOTLE\s*#?\d+|CHIPOTLE\s+ONLINE)\s*", "Chipotle"),
    (r"^(?:STARBUCKS\s+STORE\s*#?\d+|STARBUCKS\s+COFFEE)\s*", "Starbucks"),
    (r"^(?:MINT\s+MOBILE\s*\*)\s*", "Mint Mobile"),
    (r"^(?:EVERSOURCE\s+ENERGY\s*\*)\s*", "Eversource Electric"),
    (r"\s*#\d+.*$", ""),  # Strip store numbers at end like #1234
    (r"\s+STORE\s+\d+.*$", ""),
    (r"\s+\d{3,}.*$", ""),  # Strip trailing terminal/order IDs
]

DECAY_HALF_LIFE_DAYS = 180.0
LAMBDA_DECAY = math.log(2) / (DECAY_HALF_LIFE_DAYS * 86400.0)


class MerchantService:
    """Merchant normalization, fuzzy matching, and adaptive alias memory."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path

    def clean_raw_merchant_string(self, raw_name: str) -> str:
        """Strip payment processor prefixes, store numbers, and terminal IDs."""
        cleaned = raw_name.strip()
        for pattern, replacement in CLEANING_PATTERNS:
            cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE)
        # Normalize whitespace and casing
        cleaned = " ".join(cleaned.split())
        return cleaned or raw_name.strip()

    def lookup_merchant(self, raw_name: str) -> Tuple[str, str, float]:
        """Lookup canonical merchant, category, and decaying confidence score."""
        cleaned = self.clean_raw_merchant_string(raw_name)
        cleaned_key = cleaned.lower()
        now = time.time()

        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM merchant_aliases WHERE LOWER(raw_merchant) = ? OR LOWER(canonical_merchant) = ?;", (cleaned_key, cleaned_key))
            row = cursor.fetchone()
            conn.close()

            if row:
                raw_conf = float(row["confidence"])
                last_time = float(row["last_confirmed_at"])
                dt = max(0.0, now - last_time)
                # Exponential decay
                decayed_conf = max(0.5, round(raw_conf * math.exp(-LAMBDA_DECAY * dt), 2))
                return row["canonical_merchant"], row["category"], decayed_conf
        except Exception:
            pass

        # Fallback to category inference
        inferred_cat = self.infer_category_from_text(cleaned)
        return cleaned, inferred_cat, 0.75

    def record_merchant_mapping(
        self,
        raw_merchant: str,
        canonical_merchant: str,
        category: str,
        updated_by: str = "user",
    ) -> None:
        """Record or update a confirmed merchant mapping with version history."""
        cleaned_raw = self.clean_raw_merchant_string(raw_merchant).lower()
        now = time.time()

        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM merchant_aliases WHERE LOWER(raw_merchant) = ?;", (cleaned_raw,))
            existing = cursor.fetchone()

            if existing:
                prev_cat = existing["category"]
                times = int(existing["times_confirmed"]) + 1
                cursor.execute(
                    """
                    UPDATE merchant_aliases
                    SET canonical_merchant = ?, category = ?, confidence = 1.0, times_confirmed = ?, 
                        last_confirmed_at = ?, previous_category = ?, updated_by = ?
                    WHERE LOWER(raw_merchant) = ?;
                    """,
                    (canonical_merchant, category, times, now, prev_cat if prev_cat != category else existing["previous_category"], updated_by, cleaned_raw),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO merchant_aliases (raw_merchant, canonical_merchant, category, confidence, times_confirmed, last_confirmed_at, updated_by)
                    VALUES (?, ?, ?, 1.0, 1, ?, ?);
                    """,
                    (cleaned_raw, canonical_merchant, category, now, updated_by),
                )
            conn.commit()
            conn.close()
        except Exception:
            pass

    def infer_category_from_text(self, text: str) -> str:
        """Rule-based baseline category inference from merchant/item string."""
        m_lower = text.lower().strip()

        # Income & Stipend
        if any(k in m_lower for k in ("stipend", "salary", "payroll", "ta ship", "ra ship", "fellowship", "scholarship", "refund", "cashback", "income")):
            return ExpenseCategoryEnum.INCOME.value

        # Tuition & University Fees
        if any(k in m_lower for k in ("tuition", "bursar", "spire", "cics fee", "cics tuition", "umass fee", "sevis", "visa fee", "health fee", "bursar bill")):
            return ExpenseCategoryEnum.TUITION_FEES.value

        # Groceries
        if any(k in m_lower for k in ("stop & shop", "stop and shop", "trader joe", "target", "walmart", "whole foods", "aldi", "big y", "costco", "supermarket", "grocery", "groceries")):
            return ExpenseCategoryEnum.GROCERIES.value

        # Food & Dining
        if any(k in m_lower for k in ("blue wall", "berkshire", "franklin", "worcester", "hampshire", "chipotle", "starbucks", "mcdonald", "dunkin", "subway", "panda express", "dining", "restaurant", "cafe", "coffee", "lunch", "dinner", "breakfast", "food", "pizza", "burger")):
            return ExpenseCategoryEnum.FOOD_DINING.value

        # Housing & Rent
        if any(k in m_lower for k in ("rent", "apartment", "deposit", "landlord", "lease", "housing", "sublet")):
            return ExpenseCategoryEnum.HOUSING.value

        # Tech & Electronics
        if any(k in m_lower for k in ("apple", "macbook", "best buy", "amazon electronics", "dell", "lenovo", "laptop", "monitor", "keyboard", "headphones", "gadget", "electronics")):
            return ExpenseCategoryEnum.TECH.value

        # Transport & Transit
        if any(k in m_lower for k in ("pvta", "peter pan", "amtrak", "lyft", "uber", "bus", "train", "gas", "subway", "transit", "taxi")):
            return ExpenseCategoryEnum.TRANSPORT.value

        # Books & Supplies
        if any(k in m_lower for k in ("book", "textbook", "notebook", "stationery", "supplies", "university store")):
            return ExpenseCategoryEnum.BOOKS_SUPPLIES.value

        # Health & Insurance
        if any(k in m_lower for k in ("cvs", "walgreens", "pharmacy", "doctor", "dental", "uhs", "health insurance", "medicine", "clinic")):
            return ExpenseCategoryEnum.HEALTH.value

        # Subscriptions & Utilities
        if any(k in m_lower for k in ("mint mobile", "phone", "eversource", "electric", "chatgpt", "openai", "icloud", "netflix", "spotify", "wifi", "internet", "utility", "utilities")):
            return ExpenseCategoryEnum.SUBSCRIPTIONS.value

        # Travel & Relocation
        if any(k in m_lower for k in ("flight", "airline", "baggage", "luggage", "moving", "relocation")):
            return ExpenseCategoryEnum.TRAVEL_RELOCATION.value

        # Transfer & Wire
        if any(k in m_lower for k in ("wire", "remittance", "forex", "transfer")):
            return ExpenseCategoryEnum.TRANSFER_WIRE.value

        return ExpenseCategoryEnum.MISCELLANEOUS.value
