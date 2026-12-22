"""Stage 2: loading.

Line i of the parsed program gets address i. Loading needs two passes,
because a label may be used before the line that defines it:

    pass 1  give every line an address, build the symbol table,
            check instruction names and operand counts
    pass 2  turn operands into addresses and write the words to memory
"""

import re
from typing import Dict, List

from marie.alu import wrap16
from marie.errors import MarieError
from marie.isa import (CONDITION, DATA_DIRECTIVES, INSTRUCTIONS, NO_OPERAND,
                       SKIPCOND_CONDITIONS)
from marie.machine import MAX_ADDRESS, Instruction, Machine, Word
from marie.numbers import is_decimal, shorten, to_word
from marie.parser import SourceLine, is_valid_label

_HEX = re.compile(r"[0-9A-Fa-f]+")

SymbolTable = Dict[str, int]


def load_program(lines: List[SourceLine], machine: Machine) -> SymbolTable:
    """Fill the machine's memory and return the symbol table."""
    symbols = first_pass(lines)
    second_pass(lines, symbols, machine)
    return symbols


def first_pass(lines: List[SourceLine]) -> SymbolTable:
    symbols: SymbolTable = {}
    for address, line in enumerate(lines):
        if address > MAX_ADDRESS:
            raise MarieError(line.number,
                             "program does not fit in memory (address out of range)")
        if line.label is not None:
            if line.label in symbols:             # labels are case-sensitive
                raise MarieError(line.number, f"duplicate label '{line.label}'")
            symbols[line.label] = address
        _check_shape(line)
    return symbols


def _check_shape(line: SourceLine) -> None:
    """The instruction exists and has the right number of operands."""
    key = line.mnemonic.lower()
    if key in DATA_DIRECTIVES:
        needs_operand = True
    elif key in INSTRUCTIONS:
        needs_operand = INSTRUCTIONS[key].operand != NO_OPERAND
    else:
        raise MarieError(line.number, f"unknown instruction '{line.mnemonic}'")

    if needs_operand and line.operand is None:
        raise MarieError(line.number, f"missing operand for '{line.mnemonic}'")
    if not needs_operand and line.operand is not None:
        raise MarieError(line.number,
                         f"extra operand '{line.operand}' for '{line.mnemonic}'")


def second_pass(lines: List[SourceLine], symbols: SymbolTable,
                machine: Machine) -> None:
    for address, line in enumerate(lines):
        machine.write(address, _build_word(line, symbols))
        machine.source_lines[address] = line.number


def _build_word(line: SourceLine, symbols: SymbolTable) -> Word:
    key = line.mnemonic.lower()
    if key == "dec":
        return _decimal_data(line)
    if key == "hex":
        return _hex_data(line)

    spec = INSTRUCTIONS[key]
    value = None
    if spec.operand == CONDITION:
        value = _condition(line)
    elif spec.operand != NO_OPERAND:
        value = _address(line, symbols)
    return Instruction(spec.name, value, line.operand, line.number)


def _decimal_data(line: SourceLine) -> int:
    text = line.operand
    if not is_decimal(text):
        raise MarieError(line.number, f"invalid decimal number '{shorten(text)}'")
    value = to_word(text)
    if value is None:
        raise MarieError(line.number,
                         f"number out of range: {shorten(text)} (Dec must be -32768 to 32767)")
    return value


def _hex_data(line: SourceLine) -> int:
    """Hex 0000..FFFF; values from 8000 up are negative."""
    text = line.operand
    if not _HEX.fullmatch(text):
        raise MarieError(line.number, f"invalid hex number '{shorten(text)}'")
    value = int(text, 16)
    if value > 0xFFFF:
        raise MarieError(line.number,
                         f"number out of range: {shorten(text)} (Hex must be 0000 to FFFF)")
    return wrap16(value)


def _condition(line: SourceLine) -> int:
    text = line.operand
    if _HEX.fullmatch(text) and int(text, 16) in SKIPCOND_CONDITIONS:
        return int(text, 16)
    raise MarieError(line.number,
                     f"invalid Skipcond condition '{shorten(text)}' (use 000, 400 or 800)")


def _address(line: SourceLine, symbols: SymbolTable) -> int:
    """A label wins over a hex number when a word is both (for example A)."""
    text = line.operand
    if text in symbols:
        return symbols[text]
    if _HEX.fullmatch(text):
        address = int(text, 16)
        if address > MAX_ADDRESS:
            raise MarieError(line.number,
                             f"address out of range: {shorten(text)} (memory ends at FFF)")
        return address
    if is_valid_label(text):
        raise MarieError(line.number, f"undefined label '{text}'")
    raise MarieError(line.number, f"invalid operand '{shorten(text)}'")
