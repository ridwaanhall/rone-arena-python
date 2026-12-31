"""What the package sends. No test calls the network."""

import requests

from rone_arena import RoneArena


class FakeSession(requests.Session):
    def __init__(self) -> None:
        super().__init__()
        self.sent: list[dict] = []

    def request(self, **call):  # type: ignore[override]
        self.sent.append(call)
        answer = requests.Response()
        answer.status_code = 200
        answer._content = b'{"ok": true}'
        return answer


def call(**options) -> dict:
    session = FakeSession()
    RoneArena(session=session, **options).addon.ip()
    return session.sent[0]


def test_calls_the_public_address(monkeypatch):
    monkeypatch.delenv("RONE_ARENA_API_KEY", raising=False)
    sent = call()
    assert sent["url"] == "https://arena.rone.dev/api/addon/ip"
    assert "X-API-Key" not in sent["headers"]


def test_sends_the_key_it_was_given(monkeypatch):
    monkeypatch.setenv("RONE_ARENA_API_KEY", "from-the-environment")
    assert call(api_key="given")["headers"]["X-API-Key"] == "given"
    assert call()["headers"]["X-API-Key"] == "from-the-environment"
