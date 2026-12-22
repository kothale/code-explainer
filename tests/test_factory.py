import pytest

from app.parsing.factory import get_parser
from app.parsing.javascript_parser import JavaScriptParser
from app.parsing.python_parser import PythonParser


def test_returns_parser_for_language():
    assert isinstance(get_parser("python"), PythonParser)
    assert isinstance(get_parser("javascript"), JavaScriptParser)


def test_rejects_unsupported_language():
    with pytest.raises(ValueError, match="Unsupported language: ruby"):
        get_parser("ruby")
