"""Stage 3: memory and registers.

Memory is a list of 4096 words (addresses 000 to FFF). A word is either an
Instruction or an int holding a signed 16-bit number. Instructions are not
translated into binary. Unused memory holds the number 0.

Registers: AC (accumulator) and PC (address of the next instruction).
"""

from typing import Dict, List, NamedTuple, Optional, Union

MEMORY_SIZE = 4096
MAX_ADDRESS = MEMORY_SIZE - 1


class Instruction(NamedTuple):
    name: str               # canonical name, e.g. "Add"
    operand: Optional[int]  # address or Skipcond condition
    text: Optional[str]     # operand as written, for --trace
    line: int               # source line, for error messages


Word = Union[Instruction, int]


class Machine:
    def __init__(self) -> None:
        self.memory: List[Word] = [0] * MEMORY_SIZE
        self.ac = 0
        self.pc = 0
        # address -> source line of every loaded word (for "executing data")
        self.source_lines: Dict[int, int] = {}

    def read(self, address: int) -> Word:
        return self.memory[address]

    def write(self, address: int, word: Word) -> None:
        self.memory[address] = word
