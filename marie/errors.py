"""The single error type used by the whole interpreter.

Every problem found while loading or running is raised as a MarieError.
cli.py catches it and prints exactly one line on standard error:

    Error (line N): message

N is the source line number (blank and comment lines count too).
Line 0 is used when no source line is involved, for example a bad
--input value or a file that cannot be opened.
"""


class MarieError(Exception):
    """An error in a MARIE275 program, tied to one source line."""

    def __init__(self, line: int, message: str):
        super().__init__(message)
        self.line = line
        self.message = message

    def __str__(self) -> str:
        return f"Error (line {self.line}): {self.message}"
