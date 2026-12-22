"""Stage 1: parsing.

Splits every source line into (number, label, mnemonic, operand).

    "Loop,  Add One   / comment"  ->  (7, "Loop", "Add", "One")

  * everything after "/" is a comment
  * blank and comment-only lines are skipped but still counted
  * a label is a name followed by a comma at the start of the line
  * after the label: one instruction word and at most one operand

Whether the instruction exists and the operand makes sense is checked
by the loader (stage 2).
"""

import re
from typing import List, NamedTuple, Optional

from marie.errors import MarieError

# A label starts with a letter and contains only letters, digits and "_".
_LABEL = re.compile(r"[A-Za-z][A-Za-z0-9_]*")

# Only real line endings. str.splitlines() would also split on form feeds
# and other control characters, which shifts the line numbers in errors.
_LINE_END = re.compile(r"\r\n|\r|\n")


class SourceLine(NamedTuple):
    number: int
    label: Optional[str]
    mnemonic: str
    operand: Optional[str]


def is_valid_label(name: str) -> bool:
    return _LABEL.fullmatch(name) is not None


def parse_line(number: int, text: str) -> Optional[SourceLine]:
    """Parse one line; None means blank or comment only."""
    code = text.split("/", 1)[0].strip()
    if not code:
        return None

    label = None
    if "," in code:
        label, code = (part.strip() for part in code.split(",", 1))
        if not is_valid_label(label):
            raise MarieError(number, f"invalid label '{label}'")
        if not code:
            raise MarieError(number, f"label '{label}' has no instruction")

    mnemonic, *operands = code.split()
    if len(operands) > 1:
        raise MarieError(number, f"extra operand after '{mnemonic}'")
    return SourceLine(number, label, mnemonic, operands[0] if operands else None)


def parse_program(source_text: str) -> List[SourceLine]:
    """Parse a whole program. Line numbers start at 1."""
    lines = enumerate(_LINE_END.split(source_text), start=1)
    parsed = (parse_line(number, text) for number, text in lines)
    return [line for line in parsed if line is not None]
