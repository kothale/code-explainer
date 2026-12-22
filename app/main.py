from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.ai import AIError
from app.database import get_result, list_recent, save_result
from app.explainer import explain_code
from app.parsing.base import CodeSyntaxError

app = FastAPI(title="AI Code Explainer")


class SnippetRequest(BaseModel):
    language: Literal["python", "javascript"]
    code: str = Field(max_length=10_000)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/explanations", status_code=201)
def create_explanation(request: SnippetRequest) -> dict:
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Please enter some code.")
    try:
        result = explain_code(request.language, request.code).model_dump()
    except CodeSyntaxError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except AIError as error:
        raise HTTPException(status_code=502, detail=str(error))
    return {"id": save_result(result), **result}


@app.get("/api/explanations")
def list_explanations() -> list[dict]:
    return list_recent()


@app.get("/api/explanations/{snippet_id}")
def get_explanation(snippet_id: int) -> dict:
    result = get_result(snippet_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Snippet not found.")
    return {"id": snippet_id, **result}


# Must come last, because it handles every other URL.
STATIC_FOLDER = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=STATIC_FOLDER, html=True), name="static")
