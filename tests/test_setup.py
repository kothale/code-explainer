from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app


def test_health_returns_ok():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_settings_read_environment_and_hide_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    monkeypatch.setenv("LLM_MODEL", "another-model")

    settings = Settings(_env_file=None)

    assert settings.llm_model == "another-model"
    assert settings.gemini_api_key.get_secret_value() == "fake-key"
    assert "fake-key" not in repr(settings)
