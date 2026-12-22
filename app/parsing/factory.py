from app.parsing.base import CodeParser
from app.parsing.javascript_parser import JavaScriptParser
from app.parsing.python_parser import PythonParser

PARSERS = {
    "python": PythonParser,
    "javascript": JavaScriptParser,
}


def get_parser(language: str) -> CodeParser:
    if language not in PARSERS:
        raise ValueError(f"Unsupported language: {language}")
    return PARSERS[language]()
