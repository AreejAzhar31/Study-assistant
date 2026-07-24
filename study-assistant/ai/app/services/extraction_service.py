import logging
import re

import httpx
import trafilatura
from bs4 import BeautifulSoup

from app.core.tool_logging import log_tool_call

logger = logging.getLogger("ai.extraction")

_USER_AGENT = "Mozilla/5.0 (compatible; StudyAssistantBot/1.0; +educational-content-fetch)"


def _clean_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _bs4_fallback(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
        tag.decompose()
    main = soup.find("article") or soup.find("main") or soup.body or soup
    text = main.get_text(separator="\n")
    return _clean_text(text)


@log_tool_call("fetch_and_extract")
def fetch_and_extract(url: str, timeout: float = 15.0) -> str | None:
    """Downloads a page and returns clean, readable article text, or None on failure."""
    try:
        response = httpx.get(url, headers={"User-Agent": _USER_AGENT}, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        html = response.text
    except Exception as exc:  # noqa: BLE001 — network calls fail in many ways; log and move on
        logger.warning("Failed to fetch %s: %s", url, exc)
        return None

    extracted = trafilatura.extract(
        html,
        include_comments=False,
        include_tables=True,
        favor_precision=True,
        url=url,
    )
    if extracted and len(extracted.strip()) > 200:
        return _clean_text(extracted)

    # Fall back to a plain BeautifulSoup text scrape for pages trafilatura
    # can't parse well (some documentation sites, heavily templated pages).
    logger.info("trafilatura extraction too short for %s, falling back to BeautifulSoup", url)
    fallback = _bs4_fallback(html)
    return fallback if len(fallback) > 200 else None


def extract_many(urls: list[str], limit: int) -> dict[str, str]:
    """Fetches multiple URLs and returns {url: cleaned_text} for those that succeeded."""
    extracted: dict[str, str] = {}
    for url in urls[:limit]:
        text = fetch_and_extract(url)
        if text:
            extracted[url] = text
    return extracted
