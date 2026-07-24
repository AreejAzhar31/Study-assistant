"""
Supervisor + worker agent graph.

A supervisor node decides, one step at a time, which worker sub-agent should
act next (research / notes / flashcards), based on the student's free-text
instructions and what has already been produced. Each worker is a normal
LangGraph node that wraps the existing, already-tested services
(pipeline_service / generation_service / backend_client) — the graph adds
*orchestration*, it doesn't reimplement generation logic.

    START -> supervisor -> (research | notes | flashcards | END)
                 ^                |         |          |
                 +----------------+---------+----------+

Every node (including the supervisor's own routing decision) is wrapped with
@log_tool_call so a run of this graph shows up step-by-step in
logs/tool_calls.log and GET /api/v1/ai/tool-logs — the same tracing layer
used everywhere else in this service, now covering the agent graph too.
"""

import json
import logging
import re
from typing import Literal, TypedDict
from uuid import UUID

from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

from app.core.config import settings
from app.core.tool_logging import log_tool_call
from app.prompts.agent_prompts import SUPERVISOR_PROMPT
from app.schemas.ai_schemas import (
    FlashcardItem,
    NotesOut,
    SourceOut,
)
from app.services import generation_service
from app.services.backend_client import BackendClient
from app.services.pipeline_service import build_context_from_text, build_context_from_topic

logger = logging.getLogger("ai.agents")

Worker = Literal["research", "notes", "flashcards", "finish"]
MAX_STEPS = 6  # hard stop so a misbehaving LLM decision can never loop forever


class AgentState(TypedDict, total=False):
    # -- inputs --
    access_token: str
    topic: str | None
    source_text: str | None
    instructions: str
    study_pack_id: UUID | None
    persist: bool

    # -- working memory --
    completed: list[str]
    steps_taken: int
    next_worker: Worker
    route_log: list[dict]

    # -- accumulated results --
    context: str | None
    sources: list[SourceOut]
    notes: NotesOut | None
    flashcards: list[FlashcardItem]
    persisted_flashcards: int


def _get_llm(temperature: float = 0.0) -> ChatGroq:
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured. Set it in your .env file.")
    return ChatGroq(model=settings.GROQ_MODEL, api_key=settings.GROQ_API_KEY, temperature=temperature)


def _parse_json(raw: str) -> dict:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    return json.loads(cleaned)


# ---------------------------------------------------------------------------
# Supervisor node
# ---------------------------------------------------------------------------


@log_tool_call("agent_supervisor_route")
def supervisor_node(state: AgentState) -> AgentState:
    completed = state.get("completed", [])
    steps_taken = state.get("steps_taken", 0)

    if steps_taken >= MAX_STEPS:
        decision: Worker = "finish"
        reason = "Reached the maximum number of orchestration steps."
    else:
        try:
            llm = _get_llm()
            chain = SUPERVISOR_PROMPT | llm | StrOutputParser()
            raw = chain.invoke(
                {
                    "instructions": state.get("instructions") or "Create study notes.",
                    "completed": ", ".join(completed) or "(none yet)",
                    "has_context": bool(state.get("context")),
                }
            )
            parsed = _parse_json(raw)
            decision = parsed.get("next", "finish")
            reason = parsed.get("reason", "")
        except Exception as exc:  # noqa: BLE001 — fall back to a safe deterministic route
            logger.warning("Supervisor LLM routing failed, falling back to heuristic: %s", exc)
            decision, reason = _heuristic_route(state)

        if decision in completed:
            # Never repeat a worker — force progress or finish.
            decision, reason = _heuristic_route(state)

    route_log = list(state.get("route_log", []))
    route_log.append({"step": steps_taken, "decision": decision, "reason": reason})

    logger.info("Agent supervisor step=%d -> %s (%s)", steps_taken, decision, reason)

    return {
        **state,
        "next_worker": decision,
        "steps_taken": steps_taken + 1,
        "route_log": route_log,
    }


def _heuristic_route(state: AgentState) -> tuple[Worker, str]:
    """Deterministic fallback used if the LLM call fails or repeats itself."""
    completed = state.get("completed", [])
    wants_flashcards = "flashcard" in (state.get("instructions") or "").lower()
    wants_notes_only = "note" in (state.get("instructions") or "").lower() and not wants_flashcards

    if not state.get("context") and "research" not in completed:
        return "research", "No context yet; research must run first (heuristic fallback)."
    if wants_flashcards and "flashcards" not in completed:
        return "flashcards", "Instructions mention flashcards (heuristic fallback)."
    if "notes" not in completed and not (wants_flashcards and wants_notes_only is False and "flashcards" in completed):
        if "notes" not in completed:
            return "notes", "Default to notes when unspecified (heuristic fallback)."
    return "finish", "Nothing left to do (heuristic fallback)."


def _route_from_supervisor(state: AgentState) -> str:
    return state.get("next_worker", "finish")


# ---------------------------------------------------------------------------
# Worker nodes
# ---------------------------------------------------------------------------


@log_tool_call("agent_worker_research")
def research_worker(state: AgentState) -> AgentState:
    if state.get("source_text"):
        result = build_context_from_text(state["source_text"])
    elif state.get("topic"):
        result = build_context_from_topic(state["topic"])
    else:
        raise ValueError("Either 'topic' or 'source_text' is required for the research worker.")

    completed = list(state.get("completed", [])) + ["research"]
    return {**state, "context": result.context, "sources": result.sources, "completed": completed}


@log_tool_call("agent_worker_notes")
def notes_worker(state: AgentState) -> AgentState:
    topic = state.get("topic") or "the provided material"
    context = state.get("context") or ""
    result = generation_service.generate_notes(topic, context)

    persisted = False
    if state.get("persist") and state.get("study_pack_id"):
        combined = (
            f"# {topic}\n\n"
            f"## Quick Version\n{result['easy_version']}\n\n"
            f"## Detailed Version\n{result['detailed_version']}\n\n"
            f"## Revision Summary\n{result['revision_summary']}"
        )
        BackendClient(state["access_token"]).update_note(state["study_pack_id"], combined)
        persisted = True

    notes_out = NotesOut(
        easy_version=result["easy_version"],
        detailed_version=result["detailed_version"],
        revision_summary=result["revision_summary"],
        sources=state.get("sources", []),
        persisted=persisted,
    )
    completed = list(state.get("completed", [])) + ["notes"]
    return {**state, "notes": notes_out, "completed": completed}


@log_tool_call("agent_worker_flashcards")
def flashcards_worker(state: AgentState) -> AgentState:
    topic = state.get("topic") or "the provided material"
    context = state.get("context") or ""
    result = generation_service.generate_flashcards(topic, context)
    cards = [FlashcardItem(**c) for c in result.get("flashcards", [])]

    persisted_count = 0
    if state.get("persist") and state.get("study_pack_id"):
        client = BackendClient(state["access_token"])
        for card in cards:
            client.create_flashcard(state["study_pack_id"], card.front, card.back)
            persisted_count += 1

    completed = list(state.get("completed", [])) + ["flashcards"]
    return {**state, "flashcards": cards, "persisted_flashcards": persisted_count, "completed": completed}


# ---------------------------------------------------------------------------
# Graph assembly
# ---------------------------------------------------------------------------


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("research", research_worker)
    graph.add_node("notes", notes_worker)
    graph.add_node("flashcards", flashcards_worker)

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        _route_from_supervisor,
        {"research": "research", "notes": "notes", "flashcards": "flashcards", "finish": END},
    )
    # Every worker reports back to the supervisor so it can decide the next step.
    graph.add_edge("research", "supervisor")
    graph.add_edge("notes", "supervisor")
    graph.add_edge("flashcards", "supervisor")

    return graph.compile()


_compiled_graph = None


def get_compiled_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_agent(
    access_token: str,
    instructions: str,
    topic: str | None = None,
    source_text: str | None = None,
    study_pack_id: UUID | None = None,
    persist: bool = True,
) -> AgentState:
    """Entry point used by the /agent/run route."""
    initial_state: AgentState = {
        "access_token": access_token,
        "topic": topic,
        "source_text": source_text,
        "instructions": instructions,
        "study_pack_id": study_pack_id,
        "persist": persist,
        "completed": [],
        "steps_taken": 0,
        "route_log": [],
        "sources": [],
        "flashcards": [],
        "persisted_flashcards": 0,
        "notes": None,
        "context": None,
    }
    graph = get_compiled_graph()
    final_state = graph.invoke(initial_state, config={"recursion_limit": 25})
    return final_state
