import io

import pytest
from pypdf import PdfWriter

from app.services.file_reader_service import FileReadError, extract_text_from_upload


def test_reads_plain_txt():
    text = extract_text_from_upload("notes.txt", b"Recursion is a function calling itself.")
    assert "Recursion" in text


def test_rejects_unsupported_extension():
    with pytest.raises(FileReadError, match="Unsupported file type"):
        extract_text_from_upload("image.png", b"not text")


def test_rejects_empty_file():
    with pytest.raises(FileReadError, match="empty"):
        extract_text_from_upload("empty.txt", b"   \n  ")


def test_truncates_to_max_chars():
    long_text = ("word " * 20000).encode()
    result = extract_text_from_upload("big.txt", long_text, max_chars=100)
    assert len(result) == 100


def test_rejects_pdf_with_no_extractable_text():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    with pytest.raises(FileReadError, match="No extractable text"):
        extract_text_from_upload("blank.pdf", buf.getvalue())
