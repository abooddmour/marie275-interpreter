"""The MARIE275 instruction set, defined in one place.

The loader reads this table to check names and operands, and the executor
has exactly one handler for every entry (a unit test checks that).
"""

from typing import NamedTuple

# What kind of operand an instruction takes.
NO_OPERAND = "none"
ADDRESS = "address"      # a label or a hex address 000..FFF
CONDITION = "condition"  # Skipcond: 000, 400 or 800


class Spec(NamedTuple):
    name: str       # canonical spelling, e.g. "StoreI"
    operand: str    # NO_OPERAND, ADDRESS or CONDITION
    meaning: str    # register-transfer description


_SPECS = (
    # data movement
    Spec("Load", ADDRESS, "AC <- M[X]"),
    Spec("Store", ADDRESS, "M[X] <- AC"),
    Spec("Clear", NO_OPERAND, "AC <- 0"),
    # arithmetic
    Spec("Add", ADDRESS, "AC <- AC + M[X]"),
    Spec("Subt", ADDRESS, "AC <- AC - M[X]"),
    Spec("Mult", ADDRESS, "AC <- AC * M[X]"),
    Spec("Div", ADDRESS, "AC <- AC / M[X]"),
    # logic
    Spec("And", ADDRESS, "AC <- AC AND M[X]"),
    Spec("Or", ADDRESS, "AC <- AC OR M[X]"),
    Spec("Not", NO_OPERAND, "AC <- NOT AC"),
    # input and output
    Spec("Input", NO_OPERAND, "AC <- next input"),
    Spec("Output", NO_OPERAND, "print AC"),
    # control flow
    Spec("Jump", ADDRESS, "PC <- X"),
    Spec("Skipcond", CONDITION, "if condition: PC <- PC + 1"),
    Spec("Halt", NO_OPERAND, "stop"),
    # bonus: pointer instructions
    Spec("LoadI", ADDRESS, "AC <- M[M[X]]"),
    Spec("StoreI", ADDRESS, "M[M[X]] <- AC"),
    Spec("AddI", ADDRESS, "AC <- AC + M[M[X]]"),
)

# Instruction names are not case-sensitive, so the key is lower case.
INSTRUCTIONS = {spec.name.lower(): spec for spec in _SPECS}

# Directives that put a number in memory instead of an instruction.
DATA_DIRECTIVES = ("dec", "hex")

# Skipcond: 000 (AC < 0), 400 (AC = 0), 800 (AC > 0).
SKIPCOND_CONDITIONS = (0x000, 0x400, 0x800)
