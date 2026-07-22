import json
import uuid
from unittest.mock import patch

from app.schemas.ai_schemas import SourceOut
from app.services import content_service, generation_service, pipeline_service


def test_search_endpoint_requires_topic(client):
    resp = client.post("/api/v1/ai/search", json={})
    assert resp.status_code == 422


def test_generate_notes_end_to_end_mocked(client):
    fake_sources = [SourceOut(title="X", url="https://geeksforgeeks.org/x", domain="geeksforgeeks.org", snippet="s", score=0.9)]
    fake_result = pipeline_service.PipelineResult(context="Recursion is a function calling itself.", sources=fake_sources)
    fake_notes = {
        "easy_version": "Recursion = self-calling function.",
        "detailed_version": "## Recursion\nDetails here.",
        "revision_summary": "- Base case\n- Recursive case",
    }
    with patch.object(content_service, "build_context_from_topic", return_value=fake_result), \
         patch.object(generation_service, "_run", return_value=fake_notes):
        resp = client.post("/api/v1/ai/generate-notes", json={"topic": "Recursion", "persist": False})

    assert resp.status_code == 200
    body = resp.json()
    assert body["easy_version"] == fake_notes["easy_version"]
    assert body["persisted"] is False
    assert body["sources"][0]["domain"] == "geeksforgeeks.org"


def test_generate_flashcards_persists_via_backend(client):
    pack_id = str(uuid.uuid4())
    fake_result = pipeline_service.PipelineResult(context="SN1 vs SN2 context", sources=[])
    fake_cards = {"flashcards": [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]}

    created = []

    def fake_create_flashcard(self, pack_id, front, back):
        created.append((front, back))
        return {"id": str(uuid.uuid4()), "front": front, "back": back}

    with patch.object(content_service, "build_context_from_topic", return_value=fake_result), \
         patch.object(generation_service, "_run", return_value=fake_cards), \
         patch("app.services.backend_client.BackendClient.create_flashcard", new=fake_create_flashcard):
        resp = client.post(
            "/api/v1/ai/generate-flashcards",
            json={"topic": "SN1 vs SN2", "study_pack_id": pack_id, "persist": True},
            headers={"Authorization": "Bearer fake-jwt"},
        )

    assert resp.status_code == 200
    assert resp.json()["persisted_count"] == 2
    assert len(created) == 2


def test_generate_notes_persist_without_token_returns_401(client):
    fake_result = pipeline_service.PipelineResult(context="ctx", sources=[])
    with patch.object(content_service, "build_context_from_topic", return_value=fake_result):
        resp = client.post(
            "/api/v1/ai/generate-notes",
            json={"topic": "X", "study_pack_id": str(uuid.uuid4()), "persist": True},
        )
    assert resp.status_code == 401


def test_chat_requires_auth(client):
    resp = client.post("/api/v1/ai/chat", json={"message": "hi"})
    assert resp.status_code == 401


def test_upload_txt_file(client):
    files = {"file": ("notes.txt", b"Photosynthesis converts light into chemical energy.", "text/plain")}
    resp = client.post("/api/v1/ai/upload", files=files)
    assert resp.status_code == 200
    body = resp.json()
    assert body["filename"] == "notes.txt"
    assert "Photosynthesis" in body["text"]
    assert body["char_count"] == len(body["text"])


def test_upload_rejects_unsupported_type(client):
    files = {"file": ("image.png", b"not really an image", "image/png")}
    resp = client.post("/api/v1/ai/upload", files=files)
    assert resp.status_code == 422


def test_tool_logs_endpoint_reflects_recent_calls(client):
    fake_result = pipeline_service.PipelineResult(context="ctx", sources=[])
    with patch.object(content_service, "build_context_from_topic", return_value=fake_result), \
         patch.object(generation_service, "_run", return_value={"easy_version": "e", "detailed_version": "d", "revision_summary": "r"}):
        client.post("/api/v1/ai/generate-notes", json={"topic": "Logging test", "persist": False})

    resp = client.get("/api/v1/ai/tool-logs?limit=10")
    assert resp.status_code == 200
    tools = [entry["tool"] for entry in resp.json()]
    assert "gemini_generate_notes" in tools
