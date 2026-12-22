import pytest

from app.parsing.base import CodeSyntaxError
from app.parsing.javascript_parser import JavaScriptParser

FIND_MAX = """function findMax(numbers) {
  let largest = numbers[0];
  for (const number of numbers) {
    if (number > largest) {
      largest = number;
    }
  }
  return largest;
}
"""


def test_finds_blocks_with_line_numbers():
    function, loop, condition = JavaScriptParser().parse(FIND_MAX)

    assert function.kind == "function"
    assert function.name == "findMax"
    assert (function.start_line, function.end_line) == (1, 9)

    assert loop.kind == "loop"
    assert (loop.start_line, loop.end_line) == (3, 7)

    assert condition.kind == "condition"
    assert (condition.start_line, condition.end_line) == (4, 6)


@pytest.mark.parametrize(
    ("code", "kind", "name"),
    [
        ("const add = (a, b) => a + b;", "function", "add"),
        ("items.map(item => item.id);", "function", None),
        ("class Cart {}", "class", "Cart"),
        ("while (true) { break; }", "loop", None),
        ("const label = size > 5 ? 'big' : 'small';", "condition", None),
        ("try { work(); } catch (error) {}", "error_handling", None),
    ],
)
def test_recognizes_each_kind(code, kind, name):
    blocks = JavaScriptParser().parse(code)

    assert len(blocks) == 1
    assert blocks[0].kind == kind
    assert blocks[0].name == name


@pytest.mark.parametrize(
    "code",
    ["let x = 1;\nfunction broken( {", "let x = 1;\nlet y = (1 + 2;"],
)
def test_reports_line_of_syntax_error(code):
    with pytest.raises(CodeSyntaxError, match="Line 2"):
        JavaScriptParser().parse(code)
