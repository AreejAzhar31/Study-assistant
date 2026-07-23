"""
MCP server for the study assistant.

Exposes exactly two things over the Model Context Protocol so it can be
plugged into any MCP client (Claude Desktop, Cline, Continue, MCP Inspector,
...):

  * Resource  study-pack://{pack_id}/notes
        Read-only. Returns the current notes content for a study pack.

  * Tool      generate_flashcards(topic, count=10, study_pack_id=None)
        Runs the existing search -> extract -> chunk -> Gemini pipeline and
        returns a fresh set of flashcards. If study_pack_id is given, also
        persists them to that pack via the backend.

Both wrap the *same* service functions the REST API and the agent graph use
(pipeline_service, generation_service, backend_client) — the MCP layer is
just another transport in front of the same logic, and both are wrapped
with @log_tool_call so calls made through an MCP client show up in
logs/tool_calls.log / GET /api/v1/ai/tool-logs exactly like REST-triggered
calls do.

Run directly (stdio transport, what MCP clients expect by default):
    python -m app.mcp_server.server

Or point MCP Inspector at it:
    npx @modelcontextprotocol/inspector python -m app.mcp_server.server
"""

import logging
from uuid import UUID

from mcp.server.fastmcp import FastMCP

from app.core.config import settings
from app.core.tool_logging import log_tool_call
from app.services import generation_service
from app.services.backend_client import BackendClient
from app.services.pipeline_service import build_context_from_topic

logger = logging.getLogger("ai.mcp_server")

mcp = FastMCP(settings.MCP_SERVER_NAME)


def _service_token() -> str:
    if not settings.MCP_BACKEND_TOKEN:
        raise RuntimeError(
            "MCP_BACKEND_TOKEN is not configured. Log in to the backend once, "
            "copy the access token, and set MCP_BACKEND_TOKEN in ai/.env."
        )
    return settings.MCP_BACKEND_TOKEN


@mcp.resource("study-pack://{pack_id}/notes")
@log_tool_call("mcp_resource_read_notes")
def read_study_pack_notes(pack_id: str) -> str:
    """Read-only resource: the current notes content for a study pack."""
    client = BackendClient(_service_token())
    note = client.get_note(UUID(pack_id))
    content = note.get("content") if note else None
    return content or "(This study pack has no notes yet.)"


@mcp.tool()
@log_tool_call("mcp_tool_generate_flashcards")
def generate_flashcards(topic: str, count: int = 10, study_pack_id: str | None = None) -> list[dict]:
    """
    Generate flashcards for a topic by running the search -> extract ->
    chunk -> Gemini pipeline. If study_pack_id is provided, the generated
    flashcards are also persisted to that study pack via the backend.
    """
    result = build_context_from_topic(topic)
    generated = generation_service.generate_flashcards(topic, result.context, count=count)
    cards = generated.get("flashcards", [])

    if study_pack_id:
        client = BackendClient(_service_token())
        for card in cards:
            client.create_flashcard(UUID(study_pack_id), card["front"], card["back"])

    return cards


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    mcp.run(transport="stdio")
