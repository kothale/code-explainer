import pytest
from fastapi.testclient import TestClient

from app.ai import AIAnswer, AIError, BlockNote
from app.config import get_settings
from app.main import app

CODE = "def add(a, b):\n    return a + b"


class FakeAI:
    def __init__(self):
        self.calls = 0
        self.error = None
        self.answer = AIAnswer(
            explanation="`add` returns the sum of `a` and `b`.",
            block_notes=[BlockNote(block_number=1, description="Adds two values.")],
            time_complexity="O(1)",
            space_complexity="O(1)",
            optimized_code="def add(a, b):\n    return sum((a, b))",
            optimization_note="Uses sum.",
        )

    def __call__(self, language, code, blocks):
        self.calls += 1
        if self.error:
            raise self.error
        return self.answer


@pytest.fixture
def ai(monkeypatch):
    fake = FakeAI()
    monkeypatch.setattr("app.explainer.ask_ai", fake)
    return fake


@pytest.fixture
def client(ai, monkeypatch, tmp_path):
    monkeypatch.setattr(get_settings(), "database_path", str(tmp_path / "test.db"))
    return TestClient(app)


def submit(client, code=CODE, language="python"):
    return client.post(
        "/api/explanations", json={"language": language, "code": code}
    )


def test_explains_code(client):
    response = submit(client)
    data = response.json()

    assert response.status_code == 201
    assert data["explanation"] == "`add` returns the sum of `a` and `b`."
    assert data["blocks"] == [
        {
            "kind": "function",
            "name": "add",
            "start_line": 1,
            "end_line": 2,
            "description": "Adds two values.",
        }
    ]
    assert data["diff"] == [
        " def add(a, b):",
        "-    return a + b",
        "+    return sum((a, b))",
    ]
    assert data["warnings"] == []


def test_shows_warning_when_ai_invents_a_name(client, ai):
    ai.answer.explanation = "`add` calls `send_email`."

    assert "send_email" in submit(client).json()["warnings"][0]


def test_hides_broken_optimized_code(client, ai):
    ai.answer.optimized_code = "def add(:"
    data = submit(client).json()

    assert data["diff"] == []
    assert "syntax error" in data["warnings"][0]


def test_history_keeps_every_snippet(client):
    first = submit(client).json()
    second = submit(client, "const x = 1;", "javascript").json()

    history = client.get("/api/explanations").json()

    assert [item["id"] for item in history] == [second["id"], first["id"]]
    assert client.get(f"/api/explanations/{first['id']}").json() == first


def test_unknown_snippet_returns_404(client):
    assert client.get("/api/explanations/999").status_code == 404


@pytest.mark.parametrize("code", ["def broken(:", "   \n  ", "-" * 9_999 + "1"])
def test_bad_code_never_reaches_the_ai(client, ai, code):
    assert submit(client, code).status_code == 400
    assert ai.calls == 0


def test_rejects_too_long_code_and_other_languages(client):
    assert submit(client, "x" * 10_001).status_code == 422
    assert submit(client, language="ruby").status_code == 422


def test_ai_failure_returns_502(client, ai):
    ai.error = AIError("Could not reach the AI service.")
    response = submit(client)

    assert response.status_code == 502
    assert response.json()["detail"] == "Could not reach the AI service."
