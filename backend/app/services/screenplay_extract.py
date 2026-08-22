"""Screenplay text extraction for the MVP-supported formats: .txt, .fountain, .pdf.

Fountain is plain text with lightweight markup, so it's treated identically
to .txt -- ScriptParserAgent (Gemini) does the actual scene-structure
understanding from raw text, not this module.

PDF extraction uses `pypdf`, a plain parsing library (no OCR, no external AI
provider). Scanned/image-only PDFs will extract empty or near-empty text;
callers should treat a very short extraction as a signal to show the
"text-based PDFs only in this MVP" error rather than silently analyzing
nothing.
"""
from __future__ import annotations

from io import BytesIO

SUPPORTED_EXTENSIONS = {".txt", ".fountain", ".pdf"}
MIN_VIABLE_TEXT_CHARS = 200


class UnsupportedFileTypeError(ValueError):
    pass


class EmptyExtractionError(ValueError):
    pass


def extract_text(*, filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        text = _extract_pdf(content)
    elif lower.endswith(".txt") or lower.endswith(".fountain"):
        text = content.decode("utf-8", errors="replace")
    else:
        raise UnsupportedFileTypeError(
            f"Unsupported file type for '{filename}'. SceneCheck's MVP supports "
            ".txt, .fountain, and text-based .pdf screenplays."
        )

    text = text.strip()
    if len(text) < MIN_VIABLE_TEXT_CHARS:
        raise EmptyExtractionError(
            "Very little text could be extracted from this file. If this is a "
            "scanned/image-only PDF, note that SceneCheck's MVP supports "
            "text-based PDFs only (no OCR) -- try exporting a text-based PDF, "
            "or upload a .txt/.fountain screenplay instead."
        )
    return text


def _extract_pdf(content: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(content))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages_text)
