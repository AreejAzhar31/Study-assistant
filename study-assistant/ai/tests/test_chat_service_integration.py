import uuid
from unittest.mock import patch

from app.services import chat_service


class _FakePrompt:
    def __init__(self, on_invoke):
        self._on_invoke = on_invoke

    def __or__(self, other):
        return self

    def invoke(self, inputs):
        return self._on_invoke(inputs)


def test_chat_grounds_in_study_pack_notes(client):
    session_id = str(uuid.uuid4())
    pack_id = str(uuid.uuid4())
    fake_session = {
        "id": session_id,
        "study_pack_id": pack_id,
        "title": "t",
        "messages": [{"role": "user", "content": "earlier q"}, {"role": "assistant", "content": "earlier a"}],
        "memory": {},
    }
    fake_note = {"content": "SN2 is a concerted backside-attack mechanism."}
    captured = {}

    def on_chat_invoke(inputs):
        captured.update(inputs)
        return "grounded reply"

    with patch("app.services.backend_client.BackendClient.get_chat_session", return_value=fake_session), \
         patch("app.services.backend_client.BackendClient.get_note", return_value=fake_note), \
         patch("app.services.backend_client.BackendClient.list_cheat_sheets", return_value=[]), \
         patch("app.services.backend_client.BackendClient.list_flashcards", return_value=[]), \
         patch("app.services.backend_client.BackendClient.add_chat_message", return_value={}), \
         patch("app.services.backend_client.BackendClient.update_session_memory", return_value={}), \
         patch.object(chat_service, "CHAT_PROMPT", _FakePrompt(on_chat_invoke)), \
         patch.object(chat_service, "MEMORY_EXTRACTION_PROMPT", _FakePrompt(lambda i: "{}")):
        resp = client.post(
            "/api/v1/ai/chat",
            json={"session_id": session_id, "message": "explain again"},
            headers={"Authorization": "Bearer fake-jwt"},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["grounded"] is True
    assert "notes" in body["used_context_sections"]
    assert "SN2 is a concerted" in captured["context"]
    assert len(captured["history"]) == 2


def test_chat_degrades_safely_without_study_pack(client):
    session_id = str(uuid.uuid4())
    fake_session = {"id": session_id, "study_pack_id": None, "title": "t", "messages": [], "memory": {}}

    with patch("app.services.backend_client.BackendClient.get_chat_session", return_value=fake_session), \
         patch("app.services.backend_client.BackendClient.add_chat_message", return_value={}), \
         patch("app.services.backend_client.BackendClient.update_session_memory", return_value={}), \
         patch.object(chat_service, "CHAT_PROMPT", _FakePrompt(lambda i: "I don't have that in the study pack yet.")), \
         patch.object(chat_service, "MEMORY_EXTRACTION_PROMPT", _FakePrompt(lambda i: "{}")):
        resp = client.post(
            "/api/v1/ai/chat",
            json={"session_id": session_id, "message": "unrelated question"},
            headers={"Authorization": "Bearer fake-jwt"},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["grounded"] is False
    assert body["used_context_sections"] == []


def test_chat_persists_extracted_memory(client):
    session_id = str(uuid.uuid4())
    fake_session = {"id": session_id, "study_pack_id": None, "title": "t", "messages": [], "memory": {}}
    memory_writes = []

    def fake_update_memory(self, sid, memory, merge=True):
        memory_writes.append(memory)
        return {}

    with patch("app.services.backend_client.BackendClient.get_chat_session", return_value=fake_session), \
         patch("app.services.backend_client.BackendClient.add_chat_message", return_value={}), \
         patch("app.services.backend_client.BackendClient.update_session_memory", new=fake_update_memory), \
         patch.object(chat_service, "CHAT_PROMPT", _FakePrompt(lambda i: "sure, here's a simple answer")), \
         patch.object(chat_service, "MEMORY_EXTRACTION_PROMPT", _FakePrompt(lambda i: '{"skill_level": "beginner"}')):
        resp = client.post(
            "/api/v1/ai/chat",
            json={"session_id": session_id, "message": "I'm just starting out, keep it simple"},
            headers={"Authorization": "Bearer fake-jwt"},
        )

    assert resp.status_code == 200
    assert memory_writes == [{"skill_level": "beginner"}]


def test_chat_extraction_failure_does_not_break_reply(client):
    """Memory extraction is best-effort — if Gemini/JSON parsing fails there, the chat reply must still succeed."""
    session_id = str(uuid.uuid4())
    fake_session = {"id": session_id, "study_pack_id": None, "title": "t", "messages": [], "memory": {}}

    def broken_memory_invoke(_inputs):
        return "not valid json at all"

    with patch("app.services.backend_client.BackendClient.get_chat_session", return_value=fake_session), \
         patch("app.services.backend_client.BackendClient.add_chat_message", return_value={}), \
         patch.object(chat_service, "CHAT_PROMPT", _FakePrompt(lambda i: "still works")), \
         patch.object(chat_service, "MEMORY_EXTRACTION_PROMPT", _FakePrompt(broken_memory_invoke)):
        resp = client.post(
            "/api/v1/ai/chat",
            json={"session_id": session_id, "message": "hello"},
            headers={"Authorization": "Bearer fake-jwt"},
        )

    assert resp.status_code == 200
    assert resp.json()["reply"] == "still works"
