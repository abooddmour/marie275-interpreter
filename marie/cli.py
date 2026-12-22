"""Command line interface.

    python interpreter.py program.mas                 run
    python interpreter.py program.mas --input 6 7     values for Input, in order
    python interpreter.py program.mas --trace         also print a trace

Connects the stages: read -> parse -> load -> execute. A MarieError becomes
ONE line on standard error. A Python traceback is never shown.

Exit codes: 0 finished with Halt, 1 MARIE275 error, 2 bad command line.
"""

import argparse
import codecs
import sys
from typing import List, Optional, Sequence

from marie.errors import MarieError
from marie.executor import Executor
from marie.io_handler import IOHandler
from marie.loader import load_program
from marie.machine import Machine
from marie.numbers import is_decimal, shorten, to_word
from marie.parser import parse_program


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="interpreter.py",
        description="MARIE275 interpreter: runs a .mas program.")
    parser.add_argument("program", help="the .mas file to run")
    parser.add_argument("--input", nargs="*", default=[], metavar="N",
                        help="values for Input, in order (-32768 to 32767)")
    parser.add_argument("--trace", action="store_true",
                        help="print address, instruction and AC after each step (stderr)")
    return parser


def check_input_values(texts: Sequence[str]) -> List[int]:
    """Validate every --input value before the program runs (line 0)."""
    values = []
    for text in texts:
        if not is_decimal(text):
            raise MarieError(0, f"input value '{shorten(text)}' is not a whole number")
        value = to_word(text)
        if value is None:
            raise MarieError(0,
                             f"input value {shorten(text)} is out of range (-32768 to 32767)")
        values.append(value)
    return values


def read_source(path: str) -> str:
    """Read the program as text.

    Handles UTF-8 with or without a BOM, and UTF-16 (PowerShell's default).
    A stray byte in a comment must not reject the whole program, so bytes
    that cannot be decoded are replaced instead of raising.
    """
    try:
        with open(path, "rb") as file:
            data = file.read()
    except OSError as error:
        raise MarieError(0, f"cannot read file '{path}': {error.strerror}")

    utf16 = data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    return data.decode("utf-16" if utf16 else "utf-8-sig", errors="replace")


def run(program_path: str, input_texts: Sequence[str], trace: bool) -> None:
    """Run one program from start to finish."""
    inputs = check_input_values(input_texts)
    source = read_source(program_path)

    machine = Machine()
    load_program(parse_program(source), machine)        # stages 1 and 2
    Executor(machine, IOHandler(inputs, trace)).run()   # stages 4 and 5


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.program, args.input, args.trace)
    except MarieError as error:
        sys.stdout.flush()              # output before the error stays printed
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    except Exception as error:          # safety net: never show a traceback
        sys.stdout.flush()
        print(MarieError(0, f"internal error: {error}"), file=sys.stderr)
        return 1
    return 0
