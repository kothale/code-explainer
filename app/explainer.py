import difflib

from pydantic import BaseModel

from app.ai import ask_ai
from app.parsing.base import CodeBlock
from app.parsing.factory import get_parser
from app.verifier import check_explanation, check_optimized_code


class DescribedBlock(CodeBlock):
    description: str


class Explanation(BaseModel):
    language: str
    code: str
    explanation: str
    blocks: list[DescribedBlock]
    time_complexity: str
    space_complexity: str
    optimization_note: str
    diff: list[str]
    warnings: list[str]


def explain_code(language: str, code: str) -> Explanation:
    # 1. Get facts from the parser.
    parser = get_parser(language)
    blocks = parser.parse(code)

    # 2. Ask the AI to explain the code, using those facts.
    answer = ask_ai(language, code, blocks)

    # 3. Check the answer against the facts.
    warnings = check_explanation(answer.explanation, code, blocks)
    diff = []
    if answer.optimized_code:
        problem = check_optimized_code(answer.optimized_code, blocks, parser)
        if problem:
            warnings.append(problem)
        else:
            diff = make_diff(code, answer.optimized_code)

    # 4. Put it together. Line numbers come from the parser, not the AI.
    notes = {note.block_number: note.description for note in answer.block_notes}
    described_blocks = [
        DescribedBlock(**block.model_dump(), description=notes.get(number, ""))
        for number, block in enumerate(blocks, start=1)
    ]
    return Explanation(
        language=language,
        code=code,
        explanation=answer.explanation,
        blocks=described_blocks,
        time_complexity=answer.time_complexity,
        space_complexity=answer.space_complexity,
        optimization_note=answer.optimization_note,
        diff=diff,
        warnings=warnings,
    )


def make_diff(original: str, optimized: str) -> list[str]:
    old_lines = original.strip("\n").splitlines()
    new_lines = optimized.strip("\n").splitlines()
    diff = difflib.unified_diff(old_lines, new_lines, lineterm="", n=10_000)
    return list(diff)[3:]  # The first 3 lines are file headers.
