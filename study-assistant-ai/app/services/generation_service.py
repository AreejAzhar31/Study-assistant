import json
import logging
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq 

from app.core.config import settings
from app.core.tool_logging import log_tool_call
from app.prompts.templates import (
    CHEATSHEET_PROMPT,
    FLASHCARDS_PROMPT,
    MCQS_PROMPT,
    NOTES_PROMPT,
    REGENERATE_STEER_TEXT,
)

logger = logging.getLogger("ai.generation")


class GenerationError(RuntimeError):
    pass


def _get_llm(temperature: float | None = None) -> ChatGroq:
    if not settings.GROQ_API_KEY:
        raise GenerationError(
            "GROQ_API_KEY is not configured. Set it in your .env file — see .env.example."
        )
    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=temperature if temperature is not None else settings.GENERATION_TEMPERATURE,
        model_kwargs={"response_format": {"type": "json_object"}},
    )


def _parse_json_response(raw: str) -> dict:
    """Groq sometimes wraps JSON in ```json fences despite instructions — strip them."""
    cleaned = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Groq's JSON mode guarantees valid structure but sometimes leaves
        # literal newlines/tabs inside string values instead of escaping
        # them — json.loads is strict about this by default; strict=False
        # allows those control characters through.
        try:
            return json.loads(cleaned, strict=False)
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse Groq JSON output: %s\nRaw: %.500s", exc, raw)
            raise GenerationError("The AI model returned an unexpected format. Please try again.") from exc


def _steer(instructions: str | None) -> str:
    return REGENERATE_STEER_TEXT.format(instructions=instructions) if instructions else ""


def _run(prompt_template, **kwargs) -> dict:
    llm = _get_llm()
    chain = prompt_template | llm | StrOutputParser()
    raw = chain.invoke(kwargs)
    return _parse_json_response(raw)


@log_tool_call("groq_generate_notes")
def generate_notes(topic: str, context: str, instructions: str | None = None) -> dict:
    result = _run(NOTES_PROMPT, topic=topic, context=context, instructions=_steer(instructions))
    return _normalize_notes(result)


def _normalize_notes(result: dict) -> dict:
    """Groq sometimes returns revision_summary as a list of bullet strings
    instead of a single markdown string — coerce it either way."""
    summary = result.get("revision_summary")
    if isinstance(summary, list):
        result["revision_summary"] = "\n".join(f"- {item}" for item in summary)
    return result


@log_tool_call("groq_generate_flashcards")
def generate_flashcards(topic: str, context: str, count: int = 10, instructions: str | None = None) -> dict:
    return _run(
        FLASHCARDS_PROMPT, topic=topic, context=context, count=count, instructions=_steer(instructions)
    )


@log_tool_call("groq_generate_cheatsheet")
def generate_cheatsheet(topic: str, context: str, instructions: str | None = None) -> dict:
    return _run(CHEATSHEET_PROMPT, topic=topic, context=context, instructions=_steer(instructions))


@log_tool_call("groq_generate_mcqs")
def generate_mcqs(topic: str, context: str, count: int = 8) -> dict:
    return _run(MCQS_PROMPT, topic=topic, context=context, count=count)
