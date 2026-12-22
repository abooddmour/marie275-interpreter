"""The command line, run as a real process (the way it is graded)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

INTERPRETER = Path(__file__).resolve().parent.parent / "interpreter.py"


def interpret(data, *args):
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder) / "program.mas"
        program.write_bytes(data.encode() if isinstance(data, str) else data)
        return subprocess.run(
            [sys.executable, str(INTERPRETER), str(program), *args],
            capture_output=True, text=True)


ECHO = "Input\nOutput\nHalt\n"


class CliTest(unittest.TestCase):
    def test_negative_input(self):
        result = interpret(ECHO, "--input", "-5")
        self.assertEqual((result.stdout, result.returncode), ("-5\n", 0))

    def test_bad_input_values_are_rejected_before_running(self):
        for value in ("abc", "1.5", "40000", "9" * 5000, ""):
            with self.subTest(value[:10]):
                result = interpret("Halt\n", "--input", value)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(result.stderr.startswith("Error (line 0): input value"))

    def test_trace_goes_to_stderr_only(self):
        result = interpret(ECHO, "--input", "3", "--trace")
        self.assertEqual(result.stdout, "3\n")
        self.assertIn("001  Output        AC=3", result.stderr)

    def test_trace_keeps_a_space_after_long_operands(self):
        source = "Load AVeryLongLabelName\nHalt\nAVeryLongLabelName, Dec 5\n"
        self.assertIn("Load AVeryLongLabelName AC=5",
                      interpret(source, "--trace").stderr)

    def test_stray_byte_in_a_comment(self):
        result = interpret(b"/ caf\xe9\nClear\nOutput\nHalt\n")
        self.assertEqual(result.stdout, "0\n")

    def test_utf16_file(self):
        result = interpret("Clear\nOutput\nHalt\n".encode("utf-16"))
        self.assertEqual(result.stdout, "0\n")

    def test_form_feed_does_not_shift_line_numbers(self):
        result = interpret("Clear\x0c\nLod\n")
        self.assertTrue(result.stderr.startswith("Error (line 2):"))

    def test_missing_file(self):
        result = subprocess.run([sys.executable, str(INTERPRETER), "nope.mas"],
                                capture_output=True, text=True)
        self.assertTrue(result.stderr.startswith("Error (line 0):"))


if __name__ == "__main__":
    unittest.main()
