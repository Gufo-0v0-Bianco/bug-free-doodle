# Codex Test

Run the calculator with Python 3 and one of `add`, `subtract`, `multiply`, or
`divide`, followed by two numbers:

```sh
python3 calculator.py add 2 3
python3 calculator.py divide 5 2
```

The arithmetic functions can also be imported from `calculator`.
Division by zero raises `ZeroDivisionError`; the command-line interface reports
it as an error and exits with status 2.

Approximate a definite integral by quoting an expression in `x` and providing
its lower and upper bounds:

```sh
python3 calculator.py integrate 'x**2' 0 1
python3 calculator.py integrate 'sin(x)' 0 3.141592653589793
python3 calculator.py integrate '3*x**2 + 2*x + 1' 0 2 --intervals 2000
```

Expressions support numbers, `x`, `pi`, `e`, parentheses, `+`, `-`, `*`, `/`,
`**` (powers), and the one-argument functions `sin`, `cos`, `exp`, `log`
(natural logarithm), and `sqrt`. Use radians for trigonometric functions.
For expressions beginning with `-`, put options before `--` and the expression
after it, for example `python3 calculator.py integrate -- '-x' 0 1`.

Integration uses composite Simpson's rule with 1000 intervals by default;
`--intervals` must be a positive, even integer. Results are numerical
approximations whose accuracy depends on the function and interval count.
Use smooth functions that are finite over the entire interval; improper
integrals and symbolic antiderivatives are not supported. Reversing the bounds
negates the result, and equal bounds return zero. Invalid expressions,
nonfinite bounds or values, and math domain errors exit with status 2.

Python callers can pass a callable directly, for example
`integrate(lambda x: x**2, 0, 1)` after `from calculator import integrate`.

Run the tests with the standard library's test runner:

```sh
python3 -m unittest discover -v
```
