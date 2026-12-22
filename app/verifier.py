import re

from app.parsing.base import CodeBlock, CodeParser, CodeSyntaxError

ALLOWED_WORDS = {"None", "True", "False", "null", "undefined", "true", "false"}


def check_explanation(explanation: str, code: str, blocks: list[CodeBlock]) -> list[str]:
    """Compare what the AI said with what is really in the code."""
    warnings = []

    words_in_code = set(re.findall(r"[\w$]+", code)) | ALLOWED_WORDS
    for text in re.findall(r"`([^`]+)`", explanation):
        for name in re.findall(r"[A-Za-z_$][\w$]*", text):
            warning = f"The explanation mentions '{name}', which is not in your code."
            if name not in words_in_code and warning not in warnings:
                warnings.append(warning)

    has_loop = any(block.kind == "loop" for block in blocks)
    if re.search(r"\bloops?\b", explanation, re.IGNORECASE) and not has_loop:
        warnings.append(
            "The explanation mentions a loop, but the parser found no loop statement."
        )
    return warnings


def check_optimized_code(
    optimized_code: str, blocks: list[CodeBlock], parser: CodeParser
) -> str | None:
    """Return the problem with the suggested code, or None if the checks pass."""
    try:
        new_blocks = parser.parse(optimized_code)
    except CodeSyntaxError:
        return "The optimized version was hidden: it has a syntax error."

    old_names = {b.name for b in blocks if b.name and b.kind in ("function", "class")}
    new_names = {b.name for b in new_blocks}
    missing = sorted(old_names - new_names)
    if missing:
        return f"The optimized version was hidden: it lost {', '.join(missing)}."
    return None
