import ast
import textwrap

from app.parsing.base import CodeBlock, CodeParser, CodeSyntaxError

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
SHORT_LOOPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
CONDITIONS = (ast.If, ast.IfExp, ast.Match)


class PythonParser(CodeParser):
    def parse(self, code: str) -> list[CodeBlock]:
        try:
            tree = ast.parse(textwrap.dedent(code))
        except SyntaxError as error:
            raise CodeSyntaxError(f"Line {error.lineno}: {error.msg}")
        except (RecursionError, MemoryError):
            raise CodeSyntaxError("The code is nested too deeply")

        blocks = []
        for node in ast.walk(tree):
            kind = self._get_kind(node)
            if kind:
                block = CodeBlock(
                    kind=kind,
                    name=getattr(node, "name", None),
                    start_line=node.lineno,
                    end_line=node.end_lineno,
                )
                blocks.append(block)

        blocks.sort(key=lambda block: block.start_line)
        return blocks

    def _get_kind(self, node: ast.AST) -> str | None:
        if isinstance(node, FUNCTIONS):
            return "function"
        if isinstance(node, ast.ClassDef):
            return "class"
        if isinstance(node, LOOPS + SHORT_LOOPS):
            return "loop"
        if isinstance(node, CONDITIONS):
            return "condition"
        if isinstance(node, ast.Try):
            return "error_handling"
        return None
