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

Run the tests with the standard library's test runner:

```sh
python3 -m unittest discover -v
```
