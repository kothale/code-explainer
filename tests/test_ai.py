import httpx
import pytest
from pydantic import SecretStr

from app.ai import AIAnswer, AIError, ask_ai
from app.config import get_settings

ANSWER = AIAnswer(
    explanation="It adds.",
    block_notes=[],
    time_complexity="O(1)",
    space_complexity="O(1)",
    optimized_code=None,
    optimization_note="Already good.",
)


def reply(status=200, text=ANSWER.model_dump_json()):
    return httpx.Response(
        status,
        json={"candidates": [{"content": {"parts": [{"text": text}]}}]},
        request=httpx.Request("POST", "https://example.com"),
    )


@pytest.fixture
def replies(monkeypatch):
    """Prepared replies are used instead of calling Gemini."""
    prepared = []

    def fake_post(url, **kwargs):
        result = prepared.pop(0)
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(httpx, "post", fake_post)
    monkeypatch.setattr(get_settings(), "gemini_api_key", SecretStr("fake-key"))
    return prepared


def test_reads_answer(replies):
    replies.append(reply())

    assert ask_ai("python", "code", []) == ANSWER


@pytest.mark.parametrize(
    "failure",
    [reply(429), reply(503), reply(text="not json"), httpx.ReadTimeout("slow")],
)
def test_uses_backup_model_when_main_fails(replies, failure):
    replies.extend([failure, reply()])

    assert ask_ai("python", "code", []) == ANSWER


@pytest.mark.parametrize(
    ("failure", "message"),
    [
        (reply(429), "usage limit"),
        (reply(503), "busy"),
        (reply(403), "error 403"),
        (reply(text="not json"), "could not read"),
        (httpx.ReadTimeout("slow"), "Could not reach"),
    ],
)
def test_clear_error_when_both_models_fail(replies, failure, message):
    replies.extend([failure, failure])

    with pytest.raises(AIError, match=message):
        ask_ai("python", "code", [])


def test_missing_key_gives_clear_error(replies, monkeypatch):
    monkeypatch.setattr(get_settings(), "gemini_api_key", SecretStr(""))

    with pytest.raises(AIError, match="GEMINI_API_KEY"):
        ask_ai("python", "code", [])
