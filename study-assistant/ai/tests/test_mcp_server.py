from unittest.mock import patch

import pytest

from app.mcp_server import server as mcp_server


def test_generate_flashcards_tool_registered():
    import asyncio

    tools = asyncio.run(mcp_server.mcp.list_tools())
    names = [t.name for t in tools]
    assert "generate_flashcards" in names


def test_notes_resource_registered():
    import asyncio

    templates = asyncio.run(mcp_server.mcp.list_resource_templates())
    names = [t.name for t in templates]
    assert "read_study_pack_notes" in names


def test_read_study_pack_notes_requires_token(monkeypatch):
    monkeypatch.setattr(mcp_server.settings, "MCP_BACKEND_TOKEN", "")
    with pytest.raises(RuntimeError, match="MCP_BACKEND_TOKEN"):
        mcp_server.read_study_pack_notes.__wrapped__("00000000-0000-0000-0000-000000000000")


def test_read_study_pack_notes_returns_content(monkeypatch):
    monkeypatch.setattr(mcp_server.settings, "MCP_BACKEND_TOKEN", "fake-token")
    with patch.object(mcp_server.BackendClient, "get_note", return_value={"content": "Photosynthesis notes"}):
        result = mcp_server.read_study_pack_notes.__wrapped__("00000000-0000-0000-0000-000000000000")
    assert result == "Photosynthesis notes"


def test_generate_flashcards_tool_calls_pipeline_and_generation(monkeypatch):
    from app.services.pipeline_service import PipelineResult

    with patch.object(
        mcp_server, "build_context_from_topic", return_value=PipelineResult(context="ctx", sources=[])
    ), patch.object(
        mcp_server.generation_service,
        "generate_flashcards",
        return_value={"flashcards": [{"front": "Q", "back": "A"}]},
    ):
        cards = mcp_server.generate_flashcards.__wrapped__("Cell biology", 5, None)

    assert cards == [{"front": "Q", "back": "A"}]
