"""Arithmetic and logic unit: 16-bit two's complement.

Every function takes signed 16-bit ints and returns a signed 16-bit int.
Python ints never overflow, so each result is passed through wrap16().
"""

MIN_VALUE = -32768
MAX_VALUE = 32767
_MASK = 0xFFFF


def wrap16(value: int) -> int:
    """Keep the low 16 bits and read them as a signed number.

    32768 -> -32768,  60000 -> -5536,  0xFFFF -> -1
    """
    value &= _MASK
    return value - 0x10000 if value > MAX_VALUE else value


def add(a: int, b: int) -> int:
    return wrap16(a + b)


def subtract(a: int, b: int) -> int:
    return wrap16(a - b)


def multiply(a: int, b: int) -> int:
    return wrap16(a * b)


def divide(a: int, b: int) -> int:
    """Integer division rounding toward zero (-7 / 2 = -3).

    Python's // rounds down (-7 // 2 = -4), so divide the absolute values
    and restore the sign. The caller must reject b == 0.
    """
    quotient = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        quotient = -quotient
    return wrap16(quotient)          # -32768 / -1 wraps to -32768


def bit_and(a: int, b: int) -> int:
    return wrap16(a & b)


def bit_or(a: int, b: int) -> int:
    return wrap16(a | b)


def bit_not(a: int) -> int:
    return wrap16(~a)                # flips all 16 bits: Not 5 = -6
