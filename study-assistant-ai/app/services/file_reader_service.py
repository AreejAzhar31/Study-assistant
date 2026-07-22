import io
import logging

from pypdf import PdfReader

from app.core.tool_logging import log_tool_call

logger = logging.getLogger("ai.file_reader")

SUPPORTED_EXTENSIONS = {".txt", ".pdf"}


class FileReadError(ValueError):
    pass


def _read_txt(content: bytes) -> str:
    for encoding in ("utf-8", "utf-16", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise FileReadError("Could not decode the text file with any supported encoding.")


def _read_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))
    except Exception as exc:  # noqa: BLE001
        raise FileReadError(f"Could not open PDF: {exc}") from exc

    if reader.is_encrypted:
        try:
            reader.decrypt("")  # try an empty password; most study PDFs aren't protected
        except Exception:  # noqa: BLE001
            raise FileReadError("This PDF is password-protected and can't be read.")

    pages = []
    for i, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to extract text from page %d: %s", i, exc)
            text = ""
        if text.strip():
            pages.append(text)

    if not pages:
        raise FileReadError(
            "No extractable text found in this PDF — it may be a scanned/image-only "
            "document, which this plugin doesn't OCR."
        )
    return "\n\n".join(pages)


@log_tool_call("file_read")
def extract_text_from_upload(filename: str, content: bytes, max_chars: int = 40000) -> str:
    """Reads a .txt or .pdf file's bytes and returns cleaned plain text."""
    lowered = filename.lower()
    if lowered.endswith(".pdf"):
        text = _read_pdf(content)
    elif lowered.endswith(".txt"):
        text = _read_txt(content)
    else:
        ext = "." + filename.rsplit(".", 1)[-1] if "." in filename else "(none)"
        raise FileReadError(
            f"Unsupported file type {ext!r}. Only .txt and .pdf are supported by this plugin."
        )

    text = text.strip()
    if not text:
        raise FileReadError("The file appears to be empty.")
    if len(text) > max_chars:
        text = text[:max_chars]
    return text
