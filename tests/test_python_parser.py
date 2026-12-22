import pytest

from app.parsing.base import CodeSyntaxError
from app.parsing.python_parser import PythonParser

FIND_MAX = """def find_max(numbers):
    largest = numbers[0]
    for number in numbers:
        if number > largest:
            largest = number
    return largest
"""


def test_finds_blocks_with_line_numbers():
    function, loop, condition = PythonParser().parse(FIND_MAX)

    assert function.kind == "function"
    assert function.name == "find_max"
    assert (function.start_line, function.end_line) == (1, 6)

    assert loop.kind == "loop"
    assert (loop.start_line, loop.end_line) == (3, 5)

    assert condition.kind == "condition"
    assert (condition.start_line, condition.end_line) == (4, 5)


@pytest.mark.parametrize(
    ("code", "kind"),
    [
        ("class Cart:\n    pass", "class"),
        ("async def load():\n    pass", "function"),
        ("while True:\n    break", "loop"),
        ("squares = [n * n for n in range(3)]", "loop"),
        ("label = 'big' if size > 5 else 'small'", "condition"),
        ("try:\n    work()\nexcept ValueError:\n    pass", "error_handling"),
    ],
)
def test_recognizes_each_kind(code, kind):
    blocks = PythonParser().parse(code)

    assert len(blocks) == 1
    assert blocks[0].kind == kind


def test_accepts_code_copied_with_indentation():
    blocks = PythonParser().parse("    def greet():\n        return 'hi'")

    assert blocks[0].name == "greet"


def test_reports_line_of_syntax_error():
    with pytest.raises(CodeSyntaxError, match="Line 2"):
        PythonParser().parse("x = 1\ndef broken(:\n    pass")


def test_never_runs_the_code(tmp_path):
    target = tmp_path / "created.txt"

    PythonParser().parse(f"open({str(target)!r}, 'w').write('hello')")

    assert not target.exists()
