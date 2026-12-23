"""Every row of the error table, with the line it must be reported on."""

import unittest

from marie.isa import INSTRUCTIONS
from marie.executor import Executor
from tests.helpers import run

LOADING = [
    ("unknown instruction", "Lod X\nHalt\n", 1),
    ("undefined label", "Halt\nLoad Total\n", 2),
    ("duplicate label", "Loop, Halt\nLoop, Halt\n", 2),
    ("missing operand", "Add\n", 1),
    ("extra operand", "Halt 5\n", 1),
    ("two operands", "Load A B\n", 1),
    ("label alone", "Halt\nDone,\n", 2),
    ("invalid label", "1x, Halt\n", 1),
    ("Dec out of range", "Halt\nX, Dec 40000\n", 2),
    ("Hex out of range", "X, Hex 10000\n", 1),
    ("huge Dec", "Halt\nX, Dec " + "9" * 5000 + "\n", 2),
    ("address out of range", "Load 1000\n", 1),
    ("bad Skipcond", "Skipcond 200\n", 1),
    ("invalid decimal", "Halt\nX, Dec 1.5\n", 2),
    ("invalid hex", "X, Hex 0xG\n", 1),
    ("invalid operand", "Halt\nLoad 1-2\n", 2),
]

RUNNING = [
    ("division by zero", "Div Z\nHalt\nZ, Dec 0\n", 1),
    ("no input left", "\n/ c\nInput\nHalt\n", 3),
    ("instruction read as data", "Load 1\nHalt\n", 1),
    ("executing a data word", "Clear\nX, Dec 1\n", 2),
    ("executing unused memory", "Jump 100\n", 1),
    ("too many steps", "Loop, Jump Loop\n", 1),
    ("store over an instruction", "Clear\nStore 2\nHalt\n", 3),
    ("bad pointer", "LoadI P\nHalt\nP, Dec -1\n", 1),
]


class ErrorTableTest(unittest.TestCase):
    def check(self, cases):
        for name, source, line in cases:
            with self.subTest(name):
                self.assertEqual(run(source)[1], line)

    def test_loading_errors(self):
        self.check(LOADING)

    def test_running_errors(self):
        self.check(RUNNING)

    def test_output_before_an_error_is_kept(self):
        output, line, _ = run("Load X\nOutput\nDiv Z\nX, Dec 9\nZ, Dec 0\n")
        self.assertEqual((output, line), (["9"], 3))


class InstructionSetTest(unittest.TestCase):
    def test_every_instruction_has_a_handler(self):
        names = {spec.name for spec in INSTRUCTIONS.values()}
        self.assertEqual(names, set(Executor.HANDLERS))


if __name__ == "__main__":
    unittest.main()
