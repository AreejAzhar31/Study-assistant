from unittest.mock import MagicMock, patch

from app.agents.graph import build_graph, run_agent
from app.services.pipeline_service import PipelineResult


def _fake_pipeline_result():
    return PipelineResult(context="chunked context about photosynthesis", sources=[])


def test_graph_compiles():
    graph = build_graph()
    assert graph is not None


def test_research_then_notes_route(monkeypatch):
    """
    With the LLM unavailable, the heuristic fallback should still route:
    research (no context yet) -> notes (default target) -> finish,
    hitting two distinct worker sub-agents as required.
    """
    with patch("app.agents.graph.build_context_from_topic", return_value=_fake_pipeline_result()), \
         patch("app.agents.graph._get_llm", side_effect=RuntimeError("no API key in tests")), \
         patch(
             "app.agents.graph.generation_service.generate_notes",
             return_value={
                 "easy_version": "easy",
                 "detailed_version": "detailed",
                 "revision_summary": "- point one",
             },
         ):
        result = run_agent(access_token="", instructions="Explain photosynthesis", topic="Photosynthesis", persist=False)

    decisions = [step["decision"] for step in result["route_log"]]
    assert "research" in decisions
    assert "notes" in decisions
    assert decisions[-1] == "finish"
    assert result["notes"] is not None
    assert result["context"] == "chunked context about photosynthesis"


def test_flashcards_route_when_requested(monkeypatch):
    with patch("app.agents.graph.build_context_from_topic", return_value=_fake_pipeline_result()), \
         patch("app.agents.graph._get_llm", side_effect=RuntimeError("no API key in tests")), \
         patch(
             "app.agents.graph.generation_service.generate_flashcards",
             return_value={"flashcards": [{"front": "Q1", "back": "A1"}]},
         ):
        result = run_agent(
            access_token="",
            instructions="Give me flashcards on this topic",
            topic="Cell biology",
            persist=False,
        )

    decisions = [step["decision"] for step in result["route_log"]]
    assert "research" in decisions
    assert "flashcards" in decisions
    assert len(result["flashcards"]) == 1
    assert result["flashcards"][0].front == "Q1"


def test_never_repeats_a_worker(monkeypatch):
    """Even if routing logic is buggy, the same worker must never run twice."""
    with patch("app.agents.graph.build_context_from_topic", return_value=_fake_pipeline_result()), \
         patch("app.agents.graph._get_llm", side_effect=RuntimeError("no API key in tests")), \
         patch(
             "app.agents.graph.generation_service.generate_notes",
             return_value={"easy_version": "e", "detailed_version": "d", "revision_summary": "s"},
         ):
        result = run_agent(access_token="", instructions="notes please", topic="Topic", persist=False)

    decisions = [step["decision"] for step in result["route_log"] if step["decision"] != "finish"]
    assert len(decisions) == len(set(decisions)), "a worker ran more than once"
