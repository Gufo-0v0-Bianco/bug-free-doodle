"""Tests for the calculator functions and command-line interface."""

from pathlib import Path
import math
import subprocess
import sys
import unittest

from calculator import add, divide, integrate, multiply, parse_expression, subtract


class ArithmeticTests(unittest.TestCase):
    def test_arithmetic(self):
        cases = [
            (add, 2, 3, 5),
            (add, -2, -3, -5),
            (add, 0, 0.5, 0.5),
            (subtract, 8, 3, 5),
            (subtract, 3, 8, -5),
            (subtract, -2.5, -1, -1.5),
            (multiply, 4, 3, 12),
            (multiply, -2, 2.5, -5),
            (multiply, 0, 4, 0),
            (divide, 9, 3, 3),
            (divide, 5, 2, 2.5),
            (divide, -7.5, 2.5, -3),
            (divide, 0, 5, 0),
        ]
        for operation, a, b, expected in cases:
            with self.subTest(operation=operation.__name__, a=a, b=b):
                self.assertAlmostEqual(operation(a, b), expected)

    def test_division_by_zero(self):
        for numerator, denominator in [(1, 0), (0, 0), (-1, -0.0)]:
            with self.subTest(a=numerator, b=denominator):
                with self.assertRaisesRegex(ZeroDivisionError, "Cannot divide by zero"):
                    divide(numerator, denominator)


class IntegralTests(unittest.TestCase):
    def test_known_integrals(self):
        cases = [
            (lambda x: 5, -2, 3, 25),
            (lambda x: x, -2, 2, 0),
            (lambda x: x**2, 0, 1, 1 / 3),
            (lambda x: 3*x**2 + 2*x + 1, 0, 2, 14),
            (lambda x: x**3, 0, 2, 4),
            (math.sin, 0, math.pi, 2),
            (math.cos, 0, math.pi / 2, 1),
            (math.exp, 0, 1, math.e - 1),
        ]
        for function, lower, upper, expected in cases:
            with self.subTest(lower=lower, upper=upper, expected=expected):
                self.assertAlmostEqual(integrate(function, lower, upper), expected, places=10)

    def test_reversed_and_equal_bounds(self):
        self.assertAlmostEqual(integrate(lambda x: x**2, 1, 0), -1 / 3)
        self.assertEqual(integrate(lambda x: 1 / x, 0, 0), 0)

    def test_minimum_interval_count(self):
        self.assertAlmostEqual(integrate(lambda x: x**3, 0, 2, intervals=2), 4)

    def test_invalid_interval_counts(self):
        for intervals in (0, -2, 1, 3, 2.0, True):
            with self.subTest(intervals=intervals):
                with self.assertRaisesRegex(ValueError, "positive, even integer"):
                    integrate(lambda x: x, 0, 1, intervals)

    def test_nonfinite_bounds(self):
        for bound in (math.inf, -math.inf, math.nan):
            for lower, upper in ((bound, 1), (0, bound)):
                with self.subTest(lower=lower, upper=upper):
                    with self.assertRaisesRegex(ValueError, "bounds must be finite"):
                        integrate(lambda x: x, lower, upper)

    def test_nonfinite_and_complex_values(self):
        for value in (math.inf, -math.inf, math.nan, 1j):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "finite real numbers"):
                    integrate(lambda x: value, 0, 1)

    def test_undefined_integrands(self):
        with self.assertRaises(ZeroDivisionError):
            integrate(lambda x: 1 / x, -1, 1)
        with self.assertRaises(ValueError):
            integrate(math.sqrt, -1, 1)


class ExpressionTests(unittest.TestCase):
    def test_supported_expressions(self):
        cases = [
            ("5", 2, 5),
            ("x", 2, 2),
            ("-(x**2) + +2*x - 3/2", 2, -1.5),
            ("sin(x)", math.pi / 2, 1),
            ("cos(pi)", 0, -1),
            ("exp(x)", 1, math.e),
            ("log(e)", 0, 1),
            ("sqrt(x + 5)", 4, 3),
            ("sin(cos(x))", 0, math.sin(1)),
        ]
        for expression, x, expected in cases:
            with self.subTest(expression=expression):
                self.assertAlmostEqual(parse_expression(expression)(x), expected)

    def test_reject_unsupported_expressions(self):
        for expression in (
            "y", "x^2", "True", "'x'", "x.real", "[x][0]",
            "__import__('os')", "sin()", "sin(x, x)", "sin(x=x)",
            "(lambda: x)()", "[x for x in (1, 2)]",
        ):
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    parse_expression(expression)

    def test_invalid_syntax(self):
        for expression in ("", "x +", "sin("):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, "Invalid mathematical expression"):
                    parse_expression(expression)


class CommandLineTests(unittest.TestCase):
    def run_calculator(self, *arguments):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("calculator.py")), *arguments],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_operations(self):
        for operation, expected in [
            ("add", 10),
            ("subtract", 6),
            ("multiply", 16),
            ("divide", 4),
        ]:
            with self.subTest(operation=operation):
                result = self.run_calculator(operation, "8", "2")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(float(result.stdout), expected)

    def test_negative_and_fractional_operands(self):
        result = self.run_calculator("divide", "-7.5", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(float(result.stdout), -3.75)

    def test_division_by_zero(self):
        result = self.run_calculator("divide", "1", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Cannot divide by zero", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_invalid_arguments(self):
        for arguments in [
            ("power", "2", "3"),
            ("add", "hello", "3"),
            ("add", "2"),
        ]:
            with self.subTest(arguments=arguments):
                result = self.run_calculator(*arguments)
                self.assertEqual(result.returncode, 2)
                self.assertIn("error:", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_integrals(self):
        cases = [
            (("x**2", "0", "1"), 1 / 3),
            (("sin(x)", "0", str(math.pi)), 2),
            (("x**3", "0", "2", "--intervals", "2"), 4),
            (("x", "1", "0"), -0.5),
            (("--", "-x", "0", "1"), -0.5),
        ]
        for arguments, expected in cases:
            with self.subTest(arguments=arguments):
                result = self.run_calculator("integrate", *arguments)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertAlmostEqual(float(result.stdout), expected)

    def test_invalid_integrals(self):
        for arguments in (
            ("x +", "0", "1"),
            ("unknown(x)", "0", "1"),
            ("1/x", "-1", "1"),
            ("sqrt(x)", "-1", "1"),
            ("x**0.5", "-1", "1"),
            ("exp(x)", "0", "1000"),
            ("x", "0", "inf"),
            ("1e999", "0", "1"),
            ("x", "0", "1", "--intervals", "3"),
            ("x", "0"),
        ):
            with self.subTest(arguments=arguments):
                result = self.run_calculator("integrate", *arguments)
                self.assertEqual(result.returncode, 2)
                self.assertIn("error:", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
