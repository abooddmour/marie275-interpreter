"""Stage 5: input and output.

    Input   takes the next value from the --input list
    Output  prints AC on standard output, one value per line
    --trace writes one line per instruction on standard error

Standard output holds ONLY the Output values, because it is compared
exactly.
"""

import sys
from typing import Iterable

from marie.errors import MarieError
from marie.machine import Instruction


class IOHandler:
    def __init__(self, input_values: Iterable[int], trace: bool = False) -> None:
        self.input_values = list(input_values)
        self.next_index = 0
        self.trace_enabled = trace

    def read_input(self, line: int) -> int:
        """Return the next input value."""
        if self.next_index >= len(self.input_values):
            raise MarieError(line, "no input left")
        value = self.input_values[self.next_index]
        self.next_index += 1
        return value

    def write_output(self, value: int) -> None:
        # While tracing, flush at once so the two streams keep their order
        # even when both are redirected to the same file.
        print(value, flush=self.trace_enabled)

    def write_trace(self, address: int, instr: Instruction, ac: int) -> None:
        """Address in 3 hex digits, the instruction as written, then AC:

            004  Add D         AC=9
        """
        if not self.trace_enabled:
            return
        text = instr.name if instr.text is None else f"{instr.name} {instr.text}"
        print(f"{address:03X}  {text:<13} AC={ac}", file=sys.stderr)
