from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


def get_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )


def chunk_documents(texts_by_source: dict[str, str], max_total_chars: int = 24000) -> str:
    """
    Splits each source's text into chunks, then reassembles a single combined
    context string (annotated with source URLs) capped at max_total_chars so
    it fits comfortably in the Gemini prompt window alongside instructions.
    """
    splitter = get_splitter()
    combined_parts: list[str] = []
    running_len = 0

    for url, text in texts_by_source.items():
        chunks = splitter.split_text(text)
        # Keep the first couple of chunks per source — they carry the most
        # signal (intro + core explanation) and keeps the context balanced
        # across multiple sources rather than exhausting the budget on one.
        for chunk in chunks[:3]:
            block = f"[Source: {url}]\n{chunk}\n"
            if running_len + len(block) > max_total_chars:
                return "\n---\n".join(combined_parts)
            combined_parts.append(block)
            running_len += len(block)

    return "\n---\n".join(combined_parts)
