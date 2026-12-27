"""Tests for ingestion pipeline."""

import pytest
from pathlib import Path
from app.ingestion import clean_text, chunk_text, load_markdown_file


def test_clean_text():
    """Test text cleaning."""
    dirty = "  Hello   <b>world</b>  \n  test  "
    clean = clean_text(dirty)
    assert clean == "Hello world test"


def test_chunk_text_basic():
    """Test chunking."""
    text = "This is sentence one. " * 100  # Create long text
    chunks = chunk_text(text, chunk_size=100, overlap=10)

    assert len(chunks) > 1
    assert all(isinstance(c, str) for c in chunks)
    # Check overlap
    if len(chunks) > 1:
        assert chunks[0][-20:] in chunks[1]


def test_chunk_text_respects_boundaries():
    """Test that chunks don't split sentences."""
    text = "First sentence. Second sentence. Third sentence."
    chunks = chunk_text(text, chunk_size=20, overlap=5)

    for chunk in chunks:
        # Shouldn't have incomplete sentences
        assert chunk.count(".") > 0 or chunk.count("?") > 0 or chunk.count("!") > 0


def test_load_markdown_file(tmp_path):
    """Test loading markdown file."""
    md_file = tmp_path / "test.md"
    md_file.write_text("# Test Title\n\nContent here.")

    title, content = load_markdown_file(md_file)
    assert title == "Test Title"
    assert "Content here" in content


def test_load_markdown_file_no_title(tmp_path):
    """Test markdown without H1."""
    md_file = tmp_path / "test.md"
    md_file.write_text("No title here.")

    title, content = load_markdown_file(md_file)
    assert title == "Test"  # Uses filename
