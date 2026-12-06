"""Task 0. Uses a fake API client, so no internet or API key is needed."""
from types import SimpleNamespace

from tutor import llm


class FakeClient:
    def __init__(self):
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        msg = SimpleNamespace(content="pong")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


def test_level1_chat_sends_messages_and_returns_text(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(llm, "get_client", lambda: fake)
    messages = [{"role": "user", "content": "ping"}]
    assert llm.chat(messages, model="some-model") == "pong"
    assert fake.calls, "chat() never called the API"
    call = fake.calls[0]
    assert call["messages"] == messages
    assert call["model"] == "some-model"
    assert call["temperature"] == 0.0


def test_level1_ask_uses_system_and_user_messages(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(llm, "get_client", lambda: fake)
    monkeypatch.setattr(llm.config, "LLM_MODEL", "m")
    assert llm.ask("What is a heap?") == "pong"
    roles = [m["role"] for m in fake.calls[0]["messages"]]
    assert roles == ["system", "user"]
