"""Content ingestion: load, chunk, embed, store."""

import re
from pathlib import Path
from typing import Generator

from app.vector_store import get_vector_store
from app.config import load_client_config


def clean_text(text: str) -> str:
    """Clean text: remove extra whitespace, normalize."""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Split text into overlapping chunks (by tokens, rough estimate)."""
    # Rough token estimate: 1 token ≈ 4 characters
    char_chunk_size = chunk_size * 4
    char_overlap = overlap * 4

    chunks = []
    start = 0

    while start < len(text):
        end = start + char_chunk_size

        # Try to break at sentence boundary
        if end < len(text):
            last_period = text.rfind('.', start, end)
            if last_period > start + char_chunk_size * 0.8:  # At least 80% of chunk
                end = last_period + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - char_overlap

    return chunks


def load_markdown_file(path: Path) -> tuple[str, str]:
    """Load markdown file, return (title, content)."""
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract title from first H1 or use filename
    title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else path.stem.replace('_', ' ').title()

    return title, content


def ingest_client(
    client_id: str,
    source_path: str,
) -> dict:
    """
    Ingest content for a client.

    Returns: {
        "files_processed": int,
        "chunks_created": int,
        "tokens_estimated": int,
    }
    """
    source = Path(source_path)
    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    # Load client config for chunk size
    config = load_client_config(client_id)
    chunk_size = config.get('chunk_size', 500)
    overlap = config.get('chunk_overlap', 50)

    vector_store = get_vector_store()

    # Clear existing chunks for this client
    vector_store.clear_client_chunks(client_id)
    print(f"Cleared existing chunks for {client_id}")

    stats = {
        "files_processed": 0,
        "chunks_created": 0,
        "tokens_estimated": 0,
    }

    # Process markdown files
    if source.is_file():
        files = [source]
    else:
        files = list(source.glob('*.md'))

    for file_path in sorted(files):
        print(f"Processing {file_path.name}...")

        title, content = load_markdown_file(file_path)
        content = clean_text(content)

        chunks = chunk_text(content, chunk_size=chunk_size, overlap=overlap)

        # Store chunks
        ids = vector_store.store_chunks_batch(
            client_id=client_id,
            source_url=file_path.name,
            title=title,
            chunks=chunks,
        )

        stats['files_processed'] += 1
        stats['chunks_created'] += len(ids)
        stats['tokens_estimated'] += len(content) // 4  # Rough estimate

        print(f"  - {title}: {len(ids)} chunks, ~{len(content) // 4} tokens")

    print(f"\n✓ Ingestion complete for {client_id}")
    print(f"  Files: {stats['files_processed']}")
    print(f"  Chunks: {stats['chunks_created']}")
    print(f"  Tokens (est.): {stats['tokens_estimated']:,}")

    return stats
