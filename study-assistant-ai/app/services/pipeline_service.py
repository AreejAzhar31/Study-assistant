import logging

from app.core.config import settings
from app.schemas.ai_schemas import SourceOut
from app.services.chunking_service import chunk_documents
from app.services.extraction_service import extract_many
from app.services.search_service import SearchAgent

logger = logging.getLogger("ai.pipeline")


class PipelineResult:
    def __init__(self, context: str, sources: list[SourceOut]):
        self.context = context
        self.sources = sources


def build_context_from_topic(topic: str, max_sources: int | None = None) -> PipelineResult:
    """
    The core retrieval pipeline:
        topic -> Tavily search -> content extraction -> cleaning -> chunking
    Returns a single combined, chunked context string ready to hand to Gemini,
    plus the list of sources actually used (for citation / transparency).
    """
    max_sources = max_sources or settings.MAX_SOURCES_TO_EXTRACT

    agent = SearchAgent()
    sources = agent.search(topic, max_results=max_sources)

    if not sources:
        raise LookupError(
            f"No trusted educational sources were found for '{topic}'. "
            "Try rephrasing the topic or broadening it."
        )

    texts_by_url = extract_many([s.url for s in sources], limit=max_sources)
    if not texts_by_url:
        raise LookupError(
            f"Found sources for '{topic}' but could not extract readable content from any of them."
        )

    context = chunk_documents(texts_by_url)
    used_sources = [s for s in sources if s.url in texts_by_url]

    logger.info(
        "Pipeline for topic=%r: %d sources searched, %d extracted, context length=%d",
        topic,
        len(sources),
        len(texts_by_url),
        len(context),
    )
    return PipelineResult(context=context, sources=used_sources)


def build_context_from_text(source_text: str) -> PipelineResult:
    """Skip search/extraction — chunk user-supplied text directly."""
    context = chunk_documents({"user-provided": source_text})
    return PipelineResult(context=context, sources=[])
