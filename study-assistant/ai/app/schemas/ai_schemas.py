from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------


class SearchRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    max_results: int = Field(default=8, ge=1, le=15)


class SourceOut(BaseModel):
    title: str
    url: str
    domain: str
    snippet: str
    score: float = 0.0


class SearchResponse(BaseModel):
    topic: str
    sources: list[SourceOut]


# ---------------------------------------------------------------------------
# Shared generation inputs
# ---------------------------------------------------------------------------


class GenerationRequest(BaseModel):
    """
    Common shape for generate-* endpoints.

    Either `topic` (triggers a fresh search + extraction pipeline) or
    `source_text` (skip search, generate directly from provided text) must be
    given. If `study_pack_id` is set, results are written back to the backend
    via the caller's forwarded Authorization token.
    """

    topic: str | None = Field(default=None, max_length=300)
    source_text: str | None = None
    study_pack_id: UUID | None = None
    persist: bool = True
    max_sources: int = Field(default=5, ge=1, le=10)


class GeneratedSection(BaseModel):
    heading: str
    kind: Literal["bullets", "table", "code", "formula"]
    content: dict


class NotesOut(BaseModel):
    easy_version: str
    detailed_version: str
    revision_summary: str
    sources: list[SourceOut] = Field(default_factory=list)
    persisted: bool = False


class FlashcardItem(BaseModel):
    front: str
    back: str


class FlashcardsOut(BaseModel):
    flashcards: list[FlashcardItem]
    sources: list[SourceOut] = Field(default_factory=list)
    persisted_count: int = 0


class CheatSheetOut(BaseModel):
    sections: list[GeneratedSection]
    sources: list[SourceOut] = Field(default_factory=list)
    persisted_count: int = 0


class MCQItem(BaseModel):
    question: str
    options: list[str] = Field(min_length=2, max_length=6)
    correct_index: int
    explanation: str


class MCQsOut(BaseModel):
    """
    Not persisted — the current backend schema (Module 2) has no quiz table.
    Returned directly so the caller can display or store it elsewhere.
    """

    mcqs: list[MCQItem]
    sources: list[SourceOut] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Regenerate
# ---------------------------------------------------------------------------

RegenTarget = Literal["notes", "flashcards", "cheatsheet"]


class RegenerateRequest(BaseModel):
    study_pack_id: UUID
    target: RegenTarget
    topic: str | None = None
    instructions: str | None = Field(
        default=None, description="Optional steer, e.g. 'make it shorter' or 'add more examples'."
    )


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------


class ChatRequest(BaseModel):
    session_id: UUID | None = None
    study_pack_id: UUID | None = None
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    session_id: UUID | None
    reply: str
    grounded: bool
    used_context_sections: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# File upload (file-read plugin)
# ---------------------------------------------------------------------------


class UploadTextOut(BaseModel):
    filename: str
    char_count: int
    text: str


# ---------------------------------------------------------------------------
# Tool-call logging
# ---------------------------------------------------------------------------


class AgentRunRequest(BaseModel):
    """
    Input to the supervisor/worker agent graph. `instructions` is free text
    the supervisor uses to decide which worker(s) to run, e.g. 'give me
    flashcards on this' or 'just find sources, no notes yet'.
    """

    topic: str | None = Field(default=None, max_length=300)
    source_text: str | None = None
    instructions: str = Field(default="Create study notes.", max_length=500)
    study_pack_id: UUID | None = None
    persist: bool = True


class AgentRouteStep(BaseModel):
    step: int
    decision: str
    reason: str


class AgentRunOut(BaseModel):
    route_log: list[AgentRouteStep]
    sources: list[SourceOut] = Field(default_factory=list)
    notes: NotesOut | None = None
    flashcards: list[FlashcardItem] = Field(default_factory=list)
    persisted_flashcards: int = 0


class ToolLogEntry(BaseModel):
    call_id: str
    tool: str
    started_at: str
    finished_at: str | None = None
    duration_ms: float | None = None
    status: str
    error: str | None = None
    args: dict | None = None
