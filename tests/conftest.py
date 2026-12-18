import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


class FakeModel:
    def __init__(self):
        self.calls = []

    def reply(self, history, message):
        self.calls.append((list(history), message))
        return f"echo: {message}"


class FakeWhatsApp:
    def __init__(self):
        self.sent = []

    def send_text(self, to, text):
        self.sent.append((to, text))
        return True


@pytest.fixture
def model():
    return FakeModel()


@pytest.fixture
def whatsapp():
    return FakeWhatsApp()


@pytest.fixture
def make_client(tmp_path, model, whatsapp):
    def _make(**overrides):
        settings = Settings(
            database_url=f"sqlite:///{tmp_path / 'test.db'}",
            whatsapp_verify_token="verify-me",
            history_window=4,
            **overrides,
        )
        return TestClient(create_app(settings, model=model, whatsapp=whatsapp))

    return _make
