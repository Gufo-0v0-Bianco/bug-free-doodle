"""Arithmetic and numerical definite integration from the command line."""

import argparse
import ast
from collections.abc import Callable
import math
import operator


def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Subtract the second number from the first."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return a * b


def divide(a: float, b: float) -> float:
    """Divide the first number by the second, raising on division by zero."""
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b


def integrate(
    function: Callable[[float], float],
    lower: float,
    upper: float,
    intervals: int = 1000,
) -> float:
    """Approximate a definite integral using composite Simpson's rule.

    The function must be finite throughout the interval. The number of
    equal-width intervals must be a positive, even integer. Accuracy depends
    on the function and the interval count; no error bound is guaranteed.
    """
    if isinstance(intervals, bool) or not isinstance(intervals, int):
        raise ValueError("intervals must be a positive, even integer.")
    if intervals <= 0 or intervals % 2:
        raise ValueError("intervals must be a positive, even integer.")
    if not math.isfinite(lower) or not math.isfinite(upper):
        raise ValueError("Integration bounds must be finite.")
    if lower == upper:
        return 0.0

    width = (upper - lower) / intervals
    if not math.isfinite(width):
        raise ValueError("Integration interval is too large.")

    def weighted_value(index: int) -> float:
        x = lower if index == 0 else upper if index == intervals else lower + index * width
        value = function(x)
        if isinstance(value, complex) or not math.isfinite(value):
            raise ValueError("The integrand must return finite real numbers.")
        weight = 1 if index in (0, intervals) else 4 if index % 2 else 2
        return weight * value

    result = math.fsum(weighted_value(i) for i in range(intervals + 1)) * (width / 3)
    if not math.isfinite(result):
        raise ValueError("The integral result must be finite.")
    return result


def parse_expression(expression: str) -> Callable[[float], float]:
    """Parse a math expression in x without executing arbitrary Python code."""
    binary_operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }
    unary_operations = {ast.UAdd: operator.pos, ast.USub: operator.neg}
    functions = {name: getattr(math, name) for name in ("sin", "cos", "exp", "log", "sqrt")}
    constants = {"pi": math.pi, "e": math.e}

    def build(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return lambda x: node.value
        if isinstance(node, ast.Name):
            if node.id == "x":
                return lambda x: x
            if node.id in constants:
                return lambda x: constants[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in binary_operations:
            operation = binary_operations[type(node.op)]
            left, right = build(node.left), build(node.right)
            return lambda x: operation(left(x), right(x))
        if isinstance(node, ast.UnaryOp) and type(node.op) in unary_operations:
            operation = unary_operations[type(node.op)]
            operand = build(node.operand)
            return lambda x: operation(operand(x))
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in functions
            and len(node.args) == 1
            and not node.keywords
        ):
            function = functions[node.func.id]
            argument = build(node.args[0])
            return lambda x: function(argument(x))
        raise ValueError("Use numbers, x, pi, e, +, -, *, /, **, sin, cos, exp, log, or sqrt.")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as error:
        raise ValueError("Invalid mathematical expression.") from error
    return build(tree.body)


def main() -> None:
    """Parse an arithmetic or integral command, then print the result."""
    operations = {
        "add": add,
        "subtract": subtract,
        "multiply": multiply,
        "divide": divide,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    for name in operations:
        command = commands.add_parser(name)
        command.add_argument("a", type=float, help="first number")
        command.add_argument("b", type=float, help="second number")
    integral = commands.add_parser("integrate", help="approximate a definite integral")
    integral.add_argument("expression", help="quoted expression in x, e.g. 'x**2'")
    integral.add_argument("lower", type=float, help="lower bound")
    integral.add_argument("upper", type=float, help="upper bound")
    integral.add_argument("--intervals", type=int, default=1000, help="positive even count (default: 1000)")
    args = parser.parse_args()

    try:
        if args.operation == "integrate":
            result = integrate(parse_expression(args.expression), args.lower, args.upper, args.intervals)
        else:
            result = operations[args.operation](args.a, args.b)
    except (ArithmeticError, ValueError) as error:
        parser.error(str(error))
    print(result)


if __name__ == "__main__":
    main()
