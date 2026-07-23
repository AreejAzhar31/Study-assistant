import logging
from uuid import UUID

from app.schemas.ai_schemas import (
    CheatSheetOut,
    FlashcardItem,
    FlashcardsOut,
    GeneratedSection,
    GenerationRequest,
    MCQItem,
    MCQsOut,
    NotesOut,
    RegenerateRequest,
    SourceOut,
)
from app.services import generation_service
from app.services.backend_client import BackendClient
from app.services.pipeline_service import build_context_from_text, build_context_from_topic

logger = logging.getLogger("ai.content")


def _resolve_context(req: GenerationRequest) -> tuple[str, list[SourceOut], str]:
    """Returns (context, sources, topic_used)."""
    if req.source_text:
        result = build_context_from_text(req.source_text)
        topic = req.topic or "the provided material"
        return result.context, result.sources, topic
    if req.topic:
        result = build_context_from_topic(req.topic, max_sources=req.max_sources)
        return result.context, result.sources, req.topic
    raise ValueError("Either 'topic' or 'source_text' must be provided.")


def generate_notes_flow(access_token: str, req: GenerationRequest) -> NotesOut:
    context, sources, topic = _resolve_context(req)
    result = generation_service.generate_notes(topic, context)

    persisted = False
    if req.persist and req.study_pack_id:
        combined = (
            f"# {topic}\n\n"
            f"## Quick Version\n{result['easy_version']}\n\n"
            f"## Detailed Version\n{result['detailed_version']}\n\n"
            f"## Revision Summary\n{result['revision_summary']}"
        )
        BackendClient(access_token).update_note(req.study_pack_id, combined)
        persisted = True

    return NotesOut(
        easy_version=result["easy_version"],
        detailed_version=result["detailed_version"],
        revision_summary=result["revision_summary"],
        sources=sources,
        persisted=persisted,
    )


def generate_flashcards_flow(access_token: str, req: GenerationRequest, count: int = 10) -> FlashcardsOut:
    context, sources, topic = _resolve_context(req)
    result = generation_service.generate_flashcards(topic, context, count=count)
    cards = [FlashcardItem(**c) for c in result.get("flashcards", [])]

    persisted_count = 0
    if req.persist and req.study_pack_id:
        client = BackendClient(access_token)
        for card in cards:
            client.create_flashcard(req.study_pack_id, card.front, card.back)
            persisted_count += 1

    return FlashcardsOut(flashcards=cards, sources=sources, persisted_count=persisted_count)


def generate_cheatsheet_flow(access_token: str, req: GenerationRequest) -> CheatSheetOut:
    context, sources, topic = _resolve_context(req)
    result = generation_service.generate_cheatsheet(topic, context)
    sections = [GeneratedSection(**s) for s in result.get("sections", [])]

    persisted_count = 0
    if req.persist and req.study_pack_id:
        client = BackendClient(access_token)
        for section in sections:
            client.create_cheat_sheet_section(req.study_pack_id, section.heading, section.kind, section.content)
            persisted_count += 1

    return CheatSheetOut(sections=sections, sources=sources, persisted_count=persisted_count)


def generate_mcqs_flow(req: GenerationRequest, count: int = 8) -> MCQsOut:
    context, sources, topic = _resolve_context(req)
    result = generation_service.generate_mcqs(topic, context, count=count)
    mcqs = [MCQItem(**m) for m in result.get("mcqs", [])]
    return MCQsOut(mcqs=mcqs, sources=sources)


def regenerate_flow(access_token: str, req: RegenerateRequest):
    """
    Regenerates one artifact for an existing study pack. Re-derives the topic
    from the pack's title if not explicitly given, replaces prior generated
    content of that type, and always persists (that's the point of
    regenerate) unless the caller only wants a preview — handled by reusing
    the generate_* flows with persist=True.
    """
    client = BackendClient(access_token)
    pack = client.get_study_pack(req.study_pack_id)
    topic = req.topic or pack["title"]

    gen_req = GenerationRequest(topic=topic, study_pack_id=req.study_pack_id, persist=False)

    if req.target == "notes":
        context, sources, _ = _resolve_context(gen_req)
        result = generation_service.generate_notes(topic, context, instructions=req.instructions)
        combined = (
            f"# {topic}\n\n"
            f"## Quick Version\n{result['easy_version']}\n\n"
            f"## Detailed Version\n{result['detailed_version']}\n\n"
            f"## Revision Summary\n{result['revision_summary']}"
        )
        client.update_note(req.study_pack_id, combined)
        return NotesOut(**result, sources=sources, persisted=True)

    if req.target == "flashcards":
        context, sources, _ = _resolve_context(gen_req)
        result = generation_service.generate_flashcards(topic, context, instructions=req.instructions)
        cards = [FlashcardItem(**c) for c in result.get("flashcards", [])]
        # Replace: drop the old deck, write the new one.
        for old in client.list_flashcards(req.study_pack_id):
            client.delete_flashcard(UUID(old["id"]))
        for card in cards:
            client.create_flashcard(req.study_pack_id, card.front, card.back)
        return FlashcardsOut(flashcards=cards, sources=sources, persisted_count=len(cards))

    if req.target == "cheatsheet":
        context, sources, _ = _resolve_context(gen_req)
        result = generation_service.generate_cheatsheet(topic, context, instructions=req.instructions)
        sections = [GeneratedSection(**s) for s in result.get("sections", [])]
        for old in client.list_cheat_sheets(req.study_pack_id):
            client.delete_cheat_sheet_section(UUID(old["id"]))
        for section in sections:
            client.create_cheat_sheet_section(req.study_pack_id, section.heading, section.kind, section.content)
        return CheatSheetOut(sections=sections, sources=sources, persisted_count=len(sections))

    raise ValueError(f"Unknown regenerate target: {req.target}")
