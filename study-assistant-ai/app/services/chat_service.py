import logging
from uuid import UUID

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings
from app.prompts.templates import CHAT_PROMPT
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

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured. Set it in your .env file — see .env.example.")

    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GEMINI_API_KEY,
        temperature=settings.CHAT_TEMPERATURE,
    )
    chain = CHAT_PROMPT | llm | StrOutputParser()
    reply = chain.invoke({"context": context, "history": history, "message": message})

    # Persist both turns back to the backend so chat history stays authoritative there.
    client.add_chat_message(session_id, "user", message)
    client.add_chat_message(session_id, "assistant", reply)

    return ChatResponse(session_id=session_id, reply=reply, grounded=grounded, used_context_sections=used_sections)
