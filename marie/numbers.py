"""Reading decimal numbers written by the user (Dec data and --input)."""

import re
from typing import Optional

from marie.alu import MAX_VALUE, MIN_VALUE

_DECIMAL = re.compile(r"[+-]?[0-9]+")


def is_decimal(text: str) -> bool:
    return _DECIMAL.fullmatch(text) is not None


def to_word(text: str) -> Optional[int]:
    """Value of a decimal string, or None if it does not fit in 16 bits.

    The length is checked first: Python refuses to convert strings with
    thousands of digits, and such a number is out of range anyway.
    """
    digits = text.lstrip("+-").lstrip("0")
    if len(digits) > 5:
        return None
    value = int(digits or "0")
    if text.startswith("-"):
        value = -value
    return value if MIN_VALUE <= value <= MAX_VALUE else None


def shorten(text: str, limit: int = 20) -> str:
    """Keep error messages to one readable line."""
    return text if len(text) <= limit else text[:limit] + "..."
