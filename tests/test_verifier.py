from app.parsing.python_parser import PythonParser
from app.verifier import check_explanation, check_optimized_code

CODE = "def add(a, b):\n    return a + b"
BLOCKS = PythonParser().parse(CODE)


def test_correct_explanation_has_no_warnings():
    assert check_explanation("`add` returns `a` plus `b`.", CODE, BLOCKS) == []


def test_warns_about_invented_name():
    warnings = check_explanation("`add` calls `send_email`.", CODE, BLOCKS)

    assert len(warnings) == 1
    assert "send_email" in warnings[0]


def test_warns_about_invented_loop():
    warnings = check_explanation("`add` uses a loop.", CODE, BLOCKS)

    assert len(warnings) == 1
    assert "loop" in warnings[0]


def test_accepts_good_optimized_code():
    code = "def add(a, b): return a + b"

    assert check_optimized_code(code, BLOCKS, PythonParser()) is None


def test_rejects_optimized_code_with_syntax_error():
    problem = check_optimized_code("def add(:", BLOCKS, PythonParser())

    assert "syntax error" in problem


def test_rejects_optimized_code_that_renames_function():
    problem = check_optimized_code("def plus(a, b): pass", BLOCKS, PythonParser())

    assert "add" in problem
