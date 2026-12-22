"""Run a program in memory, without starting a new process."""

import contextlib
import io

from marie.errors import MarieError
from marie.executor import Executor
from marie.io_handler import IOHandler
from marie.loader import load_program
from marie.machine import Machine
from marie.parser import parse_program


def run(source, inputs=(), trace=False):
    """Return (stdout lines, error line or None, stderr text)."""
    out, err = io.StringIO(), io.StringIO()
    error_line = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            machine = Machine()
            load_program(parse_program(source), machine)
            Executor(machine, IOHandler(inputs, trace)).run()
        except MarieError as error:
            error_line = error.line
    return out.getvalue().split(), error_line, err.getvalue()
