"""16-bit arithmetic and logic at its limits."""

import unittest

from marie import alu


class AluTest(unittest.TestCase):
    def test_wraps_around(self):
        self.assertEqual(alu.add(32767, 1), -32768)
        self.assertEqual(alu.subtract(-32768, 1), 32767)
        self.assertEqual(alu.multiply(300, 200), -5536)

    def test_division_rounds_toward_zero(self):
        self.assertEqual(alu.divide(17, 5), 3)
        self.assertEqual(alu.divide(-7, 2), -3)
        self.assertEqual(alu.divide(7, -2), -3)
        self.assertEqual(alu.divide(-7, -2), 3)
        self.assertEqual(alu.divide(-32768, -1), -32768)

    def test_logic_uses_all_16_bits(self):
        self.assertEqual(alu.bit_not(5), -6)
        self.assertEqual(alu.bit_and(-1, 0x0F0F), 0x0F0F)
        self.assertEqual(alu.bit_or(-32768, 1), -32767)


if __name__ == "__main__":
    unittest.main()
