import pytest
import os
import tempfile
from summarizer import extract_text, clean_text, chunk_text


# ── extract_text tests ───────────────────────────────────────

def test_extract_txt():
    with tempfile.NamedTemporaryFile(suffix=".txt", mode="w", delete=False, encoding="utf-8") as f:
        f.write("Hello world. This is a test document.")
        path = f.name
    try:
        result = extract_text(path)
        assert "Hello world" in result
    finally:
        os.unlink(path)


def test_extract_unsupported_format():
    with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
        path = f.name
    try:
        with pytest.raises(ValueError, match="Unsupported format"):
            extract_text(path)
    finally:
        os.unlink(path)


# ── clean_text tests ─────────────────────────────────────────

def test_clean_text_whitespace():
    result = clean_text("hello   world\n\nfoo")
    assert result == "hello world foo"


def test_clean_text_non_ascii():
    result = clean_text("hello \u2019world")
    assert "\u2019" not in result


# ── chunk_text tests ─────────────────────────────────────────

def test_chunk_text_splits_long_input():
    # ~1000 words should produce more than one chunk at max_tokens=200
    text = " ".join(["word"] * 1000)
    chunks = chunk_text(text, max_tokens=200)
    assert len(chunks) > 1


def test_chunk_text_short_input():
    text = "This is a short sentence."
    chunks = chunk_text(text, max_tokens=900)
    assert len(chunks) == 1
    assert chunks[0] == text
