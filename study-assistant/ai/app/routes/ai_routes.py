import logging

from fastapi import APIRouter, File, Header, HTTPException, Query, UploadFile

from app.agents.graph import run_agent
from app.core.tool_logging import get_recent_tool_calls
from app.schemas.ai_schemas import (
    AgentRunOut,
    AgentRunRequest,
    CheatSheetOut,
    ChatRequest,
    ChatResponse,
    FlashcardsOut,
    GenerationRequest,
    MCQsOut,
    NotesOut,
    RegenerateRequest,
    SearchRequest,
    SearchResponse,
    ToolLogEntry,
    UploadTextOut,
)
from app.services import content_service
from app.services.backend_client import BackendError
from app.services.chat_service import send_message
from app.services.file_reader_service import FileReadError, extract_text_from_upload
from app.services.generation_service import GenerationError
from app.services.pipeline_service import build_context_from_topic
from app.services.search_service import SearchAgent

logger = logging.getLogger("ai.routes")

router = APIRouter(prefix="/ai", tags=["AI Agent"])


def _extract_token(authorization: str | None) -> str:
    """Endpoints that persist to the backend need the caller's own JWT,
    forwarded exactly as received (this service never mints its own)."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token — forward the user's access token.")
    return authorization.split(" ", 1)[1]


def _handle(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (GenerationError, ValueError, FileReadError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except BackendError as exc:
        raise HTTPException(status_code=exc.status_code, detail=f"Backend error: {exc.detail}") from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unhandled AI pipeline error")
        raise HTTPException(status_code=502, detail="The AI pipeline failed. Please try again.") from exc


@router.post("/search", response_model=SearchResponse)
def search(payload: SearchRequest):
    """Runs the Tavily search agent against the trusted educational domain allowlist."""

    def run():
        agent = SearchAgent()
        sources = agent.search(payload.topic, max_results=payload.max_results)
        return SearchResponse(topic=payload.topic, sources=sources)

    return _handle(run)


@router.post("/generate-notes", response_model=NotesOut)
def generate_notes(payload: GenerationRequest, authorization: str | None = Header(default=None)):
    """Full pipeline: search -> extract -> clean -> chunk -> Gemini -> easy/detailed notes + revision summary."""
    token = _extract_token(authorization) if payload.persist and payload.study_pack_id else (authorization or "")
    return _handle(content_service.generate_notes_flow, token, payload)


@router.post("/generate-flashcards", response_model=FlashcardsOut)
def generate_flashcards(payload: GenerationRequest, count: int = 10, authorization: str | None = Header(default=None)):
    token = _extract_token(authorization) if payload.persist and payload.study_pack_id else (authorization or "")
    return _handle(content_service.generate_flashcards_flow, token, payload, count)


@router.post("/generate-cheatsheet", response_model=CheatSheetOut)
def generate_cheatsheet(payload: GenerationRequest, authorization: str | None = Header(default=None)):
    token = _extract_token(authorization) if payload.persist and payload.study_pack_id else (authorization or "")
    return _handle(content_service.generate_cheatsheet_flow, token, payload)


@router.post("/generate-mcqs", response_model=MCQsOut)
def generate_mcqs(payload: GenerationRequest, count: int = 8):
    """
    Bonus endpoint (Module 3 explicitly lists MCQs as a Gemini output type).
    Not persisted — the current backend schema has no quiz/MCQ table.
    """
    return _handle(content_service.generate_mcqs_flow, payload, count)


@router.post("/regenerate")
def regenerate(payload: RegenerateRequest, authorization: str | None = Header(default=None)):
    """Re-runs the pipeline for one artifact (notes/flashcards/cheatsheet) of an existing study pack."""
    token = _extract_token(authorization)
    return _handle(content_service.regenerate_flow, token, payload)


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, authorization: str | None = Header(default=None)):
    """
    Chatbot grounded in the study pack's generated content (notes, cheat
    sheet, flashcards) and prior conversation history — both loaded from the
    backend. Explicitly instructed not to answer beyond that context.
    """
    token = _extract_token(authorization)
    return _handle(send_message, token, payload.session_id, payload.study_pack_id, payload.message)


@router.post("/upload", response_model=UploadTextOut)
async def upload_file(file: UploadFile = File(...)):
    """
    File-read plugin: extracts clean text from an uploaded .txt or .pdf file.
    The returned text can be passed straight into generate-notes/-flashcards/
    -cheatsheet as `source_text` to build a study pack from a document
    instead of a web search.
    """
    content = await file.read()

    def run():
        text = extract_text_from_upload(file.filename or "upload", content)
        return UploadTextOut(filename=file.filename or "upload", char_count=len(text), text=text)

    return _handle(run)


@router.post("/agent/run", response_model=AgentRunOut)
def agent_run(payload: AgentRunRequest, authorization: str | None = Header(default=None)):
    """
    Runs the supervisor + worker agent graph. A supervisor node decides,
    step by step, whether to route to the research worker (search + extract
    + chunk), the notes worker, and/or the flashcards worker, based on
    `instructions`. Every step is traced through the same tool-call logger
    used elsewhere (see GET /tool-logs), tagged agent_supervisor_route /
    agent_worker_research / agent_worker_notes / agent_worker_flashcards.
    """
    token = _extract_token(authorization) if payload.persist and payload.study_pack_id else (authorization or "")

    def run():
        result = run_agent(
            access_token=token,
            instructions=payload.instructions,
            topic=payload.topic,
            source_text=payload.source_text,
            study_pack_id=payload.study_pack_id,
            persist=payload.persist,
        )
        return AgentRunOut(
            route_log=result.get("route_log", []),
            sources=result.get("sources", []),
            notes=result.get("notes"),
            flashcards=result.get("flashcards", []),
            persisted_flashcards=result.get("persisted_flashcards", 0),
        )

    return _handle(run)


@router.get("/tool-logs", response_model=list[ToolLogEntry])
def tool_logs(limit: int = Query(default=50, ge=1, le=500)):
    """
    Returns the most recent tool calls made by the agent (web search, page
    extraction, Gemini generation calls, backend writes, file reads) with
    timestamps and durations — the logging hook required by the module spec.
    Also persisted to logs/tool_calls.log on disk, so history survives a
    service restart.
    """
    return get_recent_tool_calls(limit)
