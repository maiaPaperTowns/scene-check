import pytest

from app.services.screenplay_extract import (
    EmptyExtractionError,
    UnsupportedFileTypeError,
    extract_text,
)


def test_txt_extraction_returns_decoded_text():
    content = ("INT. ROOM - DAY\n\nSome dialogue here that is long enough. " * 5).encode()
    text = extract_text(filename="script.txt", content=content)
    assert "INT. ROOM" in text


def test_fountain_treated_like_txt():
    content = ("EXT. STREET - NIGHT\n\nAction line long enough to pass. " * 5).encode()
    text = extract_text(filename="script.fountain", content=content)
    assert "EXT. STREET" in text


def test_unsupported_extension_raises():
    with pytest.raises(UnsupportedFileTypeError):
        extract_text(filename="script.docx", content=b"whatever")


def test_too_short_extraction_raises():
    with pytest.raises(EmptyExtractionError):
        extract_text(filename="script.txt", content=b"too short")
