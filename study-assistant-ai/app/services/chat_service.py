import json
import logging
import re
from uuid import UUID

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

from app.core.config import settings
from app.core.tool_logging import log_tool_call
from app.prompts.templates import CHAT_PROMPT, MEMORY_EXTRACTION_PROMPT
from app.schemas.ai_schemas import ChatResponse
from app.services.backend_client import BackendClient

logger = logging.getLogger("ai.chat")

MAX_HISTORY_TURNS = 12  # keep the prompt bounded; older turns are dropped, not summarized (kept simple)
NO_STUDY_PACK_CONTEXT = (
    "No study pack is attached to this conversation yet, so there is no "
    "notes/cheat-sheet/flashcard context to ground answers in. Tell the "
    "student you can only answer generally and encourage them to open this "
    "chat from a specific study pack for grounded answers."
)


def _build_study_pack_context(client: BackendClient, study_pack_id: UUID) -> tuple[str, list[str]]:
    sections_used: list[str] = []
    parts: list[str] = []

    try:
        note = client.get_note(study_pack_id)
        if note.get("content"):
            parts.append(f"## Notes\n{note['content']}")
            sections_used.append("notes")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not load notes for pack %s: %s", study_pack_id, exc)

    try:
        sheets = client.list_cheat_sheets(study_pack_id)
        if sheets:
            rendered = []
            for s in sheets:
                rendered.append(f"### {s['heading']}\n{s['content']}")
            parts.append("## Cheat Sheet\n" + "\n\n".join(rendered))
            sections_used.append("cheat_sheet")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not load cheat sheets for pack %s: %s", study_pack_id, exc)

    try:
        cards = client.list_flashcards(study_pack_id)
        if cards:
            rendered = [f"- Q: {c['front']} / A: {c['back']}" for c in cards]
            parts.append("## Flashcards\n" + "\n".join(rendered))
            sections_used.append("flashcards")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not load flashcards for pack %s: %s", study_pack_id, exc)

    if not parts:
        return NO_STUDY_PACK_CONTEXT, []
    return "\n\n".join(parts), sections_used


def _build_history(session: dict) -> list:
    messages = session.get("messages", [])[-MAX_HISTORY_TURNS:]
    history = []
    for m in messages:
        if m["role"] == "user":
            history.append(HumanMessage(content=m["content"]))
        else:
            history.append(AIMessage(content=m["content"]))
    return history


def _get_llm(temperature: float) -> ChatGroq:
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured. Set it in your .env file — see .env.example.")
    return ChatGroq(model=settings.GROQ_MODEL, api_key=settings.GROQ_API_KEY, temperature=temperature)


def _get_json_llm(temperature: float) -> ChatGroq:
    """Same as _get_llm, but forces strict JSON output — used only for memory extraction."""
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured. Set it in your .env file — see .env.example.")
    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=temperature,
        model_kwargs={"response_format": {"type": "json_object"}},
    )


@log_tool_call("groq_extract_memory")
def _extract_memory_update(existing_memory: dict, message: str, reply: str) -> dict:
    """
    Runs a small, cheap Groq call after each turn to pull out durable facts
    worth remembering (skill level, topics covered, preferences) — this is
    what makes the agent's memory more than just transcript replay. Failures
    here are non-fatal: memory is a nice-to-have, never blocks the chat reply.
    """
    try:
        llm = _get_json_llm(temperature=0.0)
        chain = MEMORY_EXTRACTION_PROMPT | llm | StrOutputParser()
        raw = chain.invoke({"memory": json.dumps(existing_memory), "message": message, "reply": reply})
        cleaned = raw.strip()
        fence = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, re.DOTALL)
        if fence:
            cleaned = fence.group(1)
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else {}
    except Exception as exc:  # noqa: BLE001
        logger.warning("Memory extraction failed (non-fatal): %s", exc)
        return {}


def send_message(access_token: str, session_id: UUID | None, study_pack_id: UUID | None, message: str) -> ChatResponse:
    client = BackendClient(access_token)

    if session_id:
        session = client.get_chat_session(session_id)
    else:
        title = message[:60] + ("…" if len(message) > 60 else "")
        session = client.create_chat_session(title=title, study_pack_id=study_pack_id)
        session_id = UUID(session["id"])

    effective_pack_id = study_pack_id or (UUID(session["study_pack_id"]) if session.get("study_pack_id") else None)

    if effective_pack_id:
        context, used_sections = _build_study_pack_context(client, effective_pack_id)
        grounded = bool(used_sections)
    else:
        context, used_sections = NO_STUDY_PACK_CONTEXT, []
        grounded = False

    history = _build_history(session)
    memory = session.get("memory") or {}

    llm = _get_llm(settings.CHAT_TEMPERATURE)
    chain = CHAT_PROMPT | llm | StrOutputParser()
    reply = chain.invoke({
        "context": context,
        "memory": json.dumps(memory) if memory else "(none yet)",
        "history": history,
        "message": message,
    })

    # Persist both turns back to the backend so chat history stays authoritative there.
    client.add_chat_message(session_id, "user", message)
    client.add_chat_message(session_id, "assistant", reply)

    # Update durable session memory (persisted in Postgres via the backend,
    # so it survives an AI service restart — not just kept in RAM).
    memory_update = _extract_memory_update(memory, message, reply)
    if memory_update:
        client.update_session_memory(session_id, memory_update, merge=True)

    return ChatResponse(session_id=session_id, reply=reply, grounded=grounded, used_context_sections=used_sections)
