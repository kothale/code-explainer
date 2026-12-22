from abc import ABC, abstractmethod

from pydantic import BaseModel


class CodeBlock(BaseModel):
    kind: str
    name: str | None
    start_line: int
    end_line: int


class CodeSyntaxError(Exception):
    pass


class CodeParser(ABC):
    @abstractmethod
    def parse(self, code: str) -> list[CodeBlock]:
        pass
