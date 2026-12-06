"""Tests for the calculator functions and command-line interface."""

from pathlib import Path
import subprocess
import sys
import unittest

from calculator import add, divide, multiply, subtract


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


if __name__ == "__main__":
    unittest.main()
