"""Stage 4: the fetch - decode - execute loop.

    1. fetch    read the word PC points at
    2. advance  PC <- PC + 1
    3. execute  call the handler for that instruction

One small method per instruction; HANDLERS maps names to methods.
All arithmetic is done by the ALU (alu.py).
"""

from marie import alu
from marie.errors import MarieError
from marie.io_handler import IOHandler
from marie.machine import MEMORY_SIZE, Instruction, Machine

# Running more than this many instructions is treated as an infinite loop.
MAX_STEPS = 100_000


class Executor:
    def __init__(self, machine: Machine, io: IOHandler) -> None:
        self.machine = machine
        self.io = io
        self.halted = False
        self.steps = 0
        self.last_line = 0      # line of the last instruction that ran

    def run(self) -> None:
        """Run until Halt, or until a MarieError is raised."""
        while not self.halted:
            self.step()

    def step(self) -> None:
        address = self.machine.pc
        instr = self._fetch(address)
        if self.steps >= MAX_STEPS:
            raise MarieError(instr.line,
                             f"too many steps (more than {MAX_STEPS:,} instructions)")

        self.machine.pc = address + 1
        self.HANDLERS[instr.name](self, instr)
        self.steps += 1
        self.last_line = instr.line
        self.io.write_trace(address, instr, self.machine.ac)

    def _fetch(self, address: int) -> Instruction:
        """PC must point at an instruction, not at a number."""
        if address >= MEMORY_SIZE:
            raise MarieError(self.last_line,
                             "executing data: PC ran past the end of memory")
        word = self.machine.read(address)
        if not isinstance(word, Instruction):
            # A data word reports its own line; unused memory reports the
            # line of the last instruction that ran.
            line = self.machine.source_lines.get(address, self.last_line)
            raise MarieError(line, f"executing data at address {address:03X}")
        return word

    # ---------------------------------------------------------------- helpers

    def _number_at(self, instr: Instruction, address: int) -> int:
        word = self.machine.read(address)
        if isinstance(word, Instruction):
            raise MarieError(instr.line,
                             f"reading an instruction as data at address {address:03X}")
        return word

    def _operand_value(self, instr: Instruction) -> int:
        """M[X]"""
        return self._number_at(instr, instr.operand)

    def _pointer(self, instr: Instruction) -> int:
        """The address stored in M[X] (bonus instructions)."""
        pointer = self._operand_value(instr)
        if not 0 <= pointer < MEMORY_SIZE:
            raise MarieError(instr.line,
                             f"address out of range: pointer value {pointer}")
        return pointer

    def _combine(self, operation, value: int) -> None:
        """AC <- operation(AC, value)"""
        self.machine.ac = operation(self.machine.ac, value)

    # ----------------------------------------------------------- data movement

    def _load(self, instr):
        self.machine.ac = self._operand_value(instr)

    def _store(self, instr):
        self.machine.write(instr.operand, self.machine.ac)

    def _clear(self, instr):
        self.machine.ac = 0

    # -------------------------------------------------------------- arithmetic

    def _add(self, instr):
        self._combine(alu.add, self._operand_value(instr))

    def _subt(self, instr):
        self._combine(alu.subtract, self._operand_value(instr))

    def _mult(self, instr):
        self._combine(alu.multiply, self._operand_value(instr))

    def _div(self, instr):
        divisor = self._operand_value(instr)
        if divisor == 0:
            raise MarieError(instr.line, "division by zero")
        self._combine(alu.divide, divisor)

    # ------------------------------------------------------------------- logic

    def _and(self, instr):
        self._combine(alu.bit_and, self._operand_value(instr))

    def _or(self, instr):
        self._combine(alu.bit_or, self._operand_value(instr))

    def _not(self, instr):
        self.machine.ac = alu.bit_not(self.machine.ac)

    # -------------------------------------------------------- input and output

    def _input(self, instr):
        self.machine.ac = self.io.read_input(instr.line)

    def _output(self, instr):
        self.io.write_output(self.machine.ac)

    # ----------------------------------------------------------------- control

    def _jump(self, instr):
        self.machine.pc = instr.operand

    def _skipcond(self, instr):
        ac = self.machine.ac
        holds = {0x000: ac < 0, 0x400: ac == 0, 0x800: ac > 0}[instr.operand]
        if holds:
            self.machine.pc += 1

    def _halt(self, instr):
        self.halted = True

    # ---------------------------------------------------------- bonus pointers

    def _loadi(self, instr):
        self.machine.ac = self._number_at(instr, self._pointer(instr))

    def _storei(self, instr):
        self.machine.write(self._pointer(instr), self.machine.ac)

    def _addi(self, instr):
        self._combine(alu.add, self._number_at(instr, self._pointer(instr)))

    HANDLERS = {
        "Load": _load, "Store": _store, "Clear": _clear,
        "Add": _add, "Subt": _subt, "Mult": _mult, "Div": _div,
        "And": _and, "Or": _or, "Not": _not,
        "Input": _input, "Output": _output,
        "Jump": _jump, "Skipcond": _skipcond, "Halt": _halt,
        "LoadI": _loadi, "StoreI": _storei, "AddI": _addi,
    }
