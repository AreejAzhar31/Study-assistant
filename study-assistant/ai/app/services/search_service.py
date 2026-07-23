import logging
from urllib.parse import urlparse

from tavily import TavilyClient

from app.core.config import settings
from app.core.tool_logging import log_tool_call
from app.schemas.ai_schemas import SourceOut

logger = logging.getLogger("ai.search")

# Paths that indicate a paid/gated page even on an otherwise-trusted domain.
_PAID_PATH_HINTS = ["/pricing", "/checkout", "/cart", "/subscribe", "/premium"]


def _domain_of(url: str) -> str:
    netloc = urlparse(url).netloc.lower()
    return netloc[4:] if netloc.startswith("www.") else netloc


def _is_trusted(url: str) -> bool:
    domain = _domain_of(url)
    if not any(domain == d or domain.endswith("." + d) for d in settings.TRUSTED_DOMAINS):
        return False

    path = urlparse(url).path.lower()
    if any(hint in path for hint in _PAID_PATH_HINTS):
        return False

    # Udemy is a paid marketplace overall — only keep pages that look like
    # free-course landing/content pages, filtered further downstream anyway
    # since we never pay to unlock content, only read what's public.
    if domain.endswith("udemy.com"):
        return any(hint in url.lower() for hint in settings.UDEMY_FREE_PATH_HINTS)

    return True


class SearchAgent:
    """Wraps the Tavily API, restricting results to a curated allowlist of
    trusted educational domains and filtering out paid/low-quality pages."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or settings.TAVILY_API_KEY
        self._client: TavilyClient | None = None

    @property
    def client(self) -> TavilyClient:
        if not self._api_key:
            raise RuntimeError(
                "TAVILY_API_KEY is not configured. Set it in your .env file — see .env.example."
            )
        if self._client is None:
            self._client = TavilyClient(api_key=self._api_key)
        return self._client

    def search(self, topic: str, max_results: int | None = None) -> list[SourceOut]:
        return self._search_logged(topic, max_results)

    @log_tool_call("web_search")
    def _search_logged(self, topic: str, max_results: int | None = None) -> list[SourceOut]:
        max_results = max_results or settings.TAVILY_MAX_RESULTS

        # Ask Tavily to bias toward our allowlist directly; we still filter
        # again locally since Tavily's include_domains is a soft hint.
        raw = self.client.search(
            query=f"{topic} tutorial explanation examples",
            search_depth="advanced",
            max_results=max_results * 2,  # over-fetch, then filter down
            include_domains=settings.TRUSTED_DOMAINS,
        )

        results = raw.get("results", [])
        sources: list[SourceOut] = []
        domain_counts: dict[str, int] = {}

        for r in results:
            url = r.get("url", "")
            if not url or not _is_trusted(url):
                continue
            domain = _domain_of(url)
            # Keep source diversity: at most 2 pages per domain.
            if domain_counts.get(domain, 0) >= 2:
                continue
            domain_counts[domain] = domain_counts.get(domain, 0) + 1

            sources.append(
                SourceOut(
                    title=r.get("title") or domain,
                    url=url,
                    domain=domain,
                    snippet=(r.get("content") or "")[:400],
                    score=float(r.get("score") or 0.0),
                )
            )
            if len(sources) >= max_results:
                break

        if not sources:
            logger.warning("No trusted sources found for topic=%r", topic)

        return sources
