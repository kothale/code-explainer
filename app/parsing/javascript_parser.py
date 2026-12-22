import tree_sitter_javascript
from tree_sitter import Language, Node, Parser

from app.parsing.base import CodeBlock, CodeParser, CodeSyntaxError

JAVASCRIPT = Language(tree_sitter_javascript.language())

KINDS = {
    "function_declaration": "function",
    "generator_function_declaration": "function",
    "function_expression": "function",
    "arrow_function": "function",
    "method_definition": "function",
    "class_declaration": "class",
    "for_statement": "loop",
    "for_in_statement": "loop",
    "while_statement": "loop",
    "do_statement": "loop",
    "if_statement": "condition",
    "ternary_expression": "condition",
    "switch_statement": "condition",
    "try_statement": "error_handling",
}


class JavaScriptParser(CodeParser):
    def parse(self, code: str) -> list[CodeBlock]:
        tree = Parser(JAVASCRIPT).parse(code.encode())

        blocks = []
        nodes = [tree.root_node]
        while nodes:
            node = nodes.pop()
            nodes.extend(node.children)
            start_line = node.start_point.row + 1

            if node.is_error or node.is_missing:
                raise CodeSyntaxError(f"Line {start_line}: invalid syntax")

            kind = KINDS.get(node.type)
            if kind:
                block = CodeBlock(
                    kind=kind,
                    name=self._get_name(node, kind),
                    start_line=start_line,
                    end_line=node.end_point.row + 1,
                )
                blocks.append(block)

        blocks.sort(key=lambda block: block.start_line)
        return blocks

    def _get_name(self, node: Node, kind: str) -> str | None:
        name = node.child_by_field_name("name")

        # In "const add = () => ...", the name belongs to the variable.
        if name is None and kind == "function":
            name = node.parent.child_by_field_name("name")

        return name.text.decode() if name else None
