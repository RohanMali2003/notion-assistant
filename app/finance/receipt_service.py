"""Finances 2.0: Perceptual Image Hashing & Multi-Signal Receipt Confirmation."""

import hashlib
import io
from typing import List, Optional, Tuple


def compute_dhash(image_bytes: bytes, hash_size: int = 8) -> str:
    """Compute 64-bit difference hash (dHash) from image bytes for perceptual deduplication."""
    try:
        from PIL import Image

        img = Image.open(io.BytesIO(image_bytes)).convert("L")
        # Resize to (width = hash_size + 1, height = hash_size)
        img = img.resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(img.getdata())

        difference = []
        for row in range(hash_size):
            for col in range(hash_size):
                pixel_left = pixels[row * (hash_size + 1) + col]
                pixel_right = pixels[row * (hash_size + 1) + col + 1]
                difference.append(pixel_left > pixel_right)

        # Convert boolean list to hexadecimal string
        decimal_val = 0
        hex_str = []
        for index, val in enumerate(difference):
            if val:
                decimal_val += 2 ** (index % 4)
            if (index % 4) == 3:
                hex_str.append(hex(decimal_val)[2:])
                decimal_val = 0
        return "".join(hex_str)
    except Exception:
        # Fallback hash if PIL is unavailable
        return hashlib.sha256(image_bytes).hexdigest()[:16]


def hamming_distance(hash1: str, hash2: str) -> int:
    """Compute Hamming distance between two hexadecimal hashes."""
    if len(hash1) != len(hash2):
        return 999
    try:
        val1 = int(hash1, 16)
        val2 = int(hash2, 16)
        xor_val = val1 ^ val2
        return bin(xor_val).count("1")
    except ValueError:
        return 999


def is_perceptual_duplicate(dhash_hex: str, known_hashes: List[str], max_distance: int = 6) -> bool:
    """Check if a receipt image is a perceptual duplicate (e.g. compressed or resized)."""
    for known in known_hashes:
        if hamming_distance(dhash_hex, known) <= max_distance:
            return True
    return False


def evaluate_receipt_confirmation_heuristics(
    amount: float,
    ocr_confidence: float = 1.0,
    merchant_name: str = "",
    category: str = "",
    is_known_merchant: bool = True,
    math_valid: bool = True,
) -> Tuple[bool, Optional[str]]:
    """Multi-signal heuristic evaluator to decide if human-in-the-loop confirmation is needed."""
    # 1. High outlay guardrail
    if amount >= 150.0:
        return True, f"High outlay ($ {amount:,.2f}) requires user confirmation"

    # 2. Low OCR confidence
    if ocr_confidence < 0.85:
        return True, f"Low OCR extraction confidence ({int(ocr_confidence * 100)}%)"

    # 3. Arithmetic mismatch on receipt
    if not math_valid:
        return True, "Subtotal and tax lines on receipt do not sum to total"

    # 4. Unknown merchant and uncertain category
    if not is_known_merchant and category in ("Miscellaneous", "📦 Miscellaneous"):
        return True, "Unknown merchant and unclassified expense category"

    return False, None
