"""Headless tests for CalcEngine — no GUI required."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sci_calc import CalcEngine, __version__


class TestCalcEngine(unittest.TestCase):
    def setUp(self):
        self.engine = CalcEngine()

    def calc(self, expr):
        return self.engine.fmt(self.engine.evaluate(expr))

    def test_basic_arithmetic(self):
        self.assertEqual(self.calc("2 + 3 * 4"), "14")
        self.assertEqual(self.calc("(2 + 3) * 4"), "20")

    def test_decimal_precision(self):
        # the headline feature: no binary floating-point surprises
        self.assertEqual(self.calc("0.1 + 0.2"), "0.3")

    def test_power_operator(self):
        self.assertEqual(self.calc("2^10"), "1024")

    def test_factorial(self):
        self.assertEqual(self.calc("5!"), "120")
        self.assertEqual(self.calc("(2+3)!"), "120")

    def test_trig_degrees_mode(self):
        self.assertEqual(self.calc("sin(30)"), "0.5")
        self.assertEqual(self.calc("asin(0.5)"), "30")

    def test_trig_radians_mode(self):
        self.engine.degrees_mode = False
        self.assertEqual(self.calc("cos(0)"), "1")

    def test_functions(self):
        self.assertEqual(self.calc("sqrt(2)"), "1.4142135623730950488")
        self.assertEqual(self.calc("ln(e)"), "1")
        self.assertEqual(self.calc("log(1000)"), "3")
        self.assertEqual(self.calc("mod(10, 3)"), "1")
        self.assertEqual(self.calc("abs(-7)"), "7")
        self.assertEqual(self.calc("floor(2.9)"), "2")
        self.assertEqual(self.calc("ceil(2.1)"), "3")

    def test_ans_variable(self):
        self.calc("6 * 7")
        self.assertEqual(self.calc("ans + 8"), "50")

    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            self.engine.evaluate("1 / 0")

    def test_complex_result_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.evaluate("sqrt(-1)")

    def test_empty_expression_rejected(self):
        with self.assertRaises(ValueError):
            self.engine.evaluate("   ")

    def test_invalid_characters_rejected(self):
        for expr in ("__import__('os')", "x = 1", "'a' * 3", "[1,2]"):
            with self.assertRaises(ValueError):
                self.engine.evaluate(expr)

    def test_version_is_semver(self):
        parts = __version__.split(".")
        self.assertEqual(len(parts), 3)
        for part in parts:
            self.assertTrue(part.isdigit(), f"non-numeric version part: {part}")


if __name__ == "__main__":
    unittest.main()
