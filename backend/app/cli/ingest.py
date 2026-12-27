"""Ingestion CLI: load content from files, chunk, embed, and store in vector DB."""

import argparse
from pathlib import Path


def ingest_client(client_id: str, source: str, url: str = None):
    """
    Ingest content for a client.

    Args:
        client_id: Client folder name (e.g., "sparklenest")
        source: Path to content directory or file
        url: If provided, crawl the domain (not in Phase 1)
    """
    # TODO: Implement in Phase 2
    # 1. Load from markdown/HTML/PDF
    # 2. Clean text
    # 3. Chunk with overlap
    # 4. Embed with LLM
    # 5. Store in Postgres + pgvector
    # 6. Print stats (chunks created, tokens used)

    print(f"TODO: Ingest {client_id} from {source}")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Ingest content for a client")
    parser.add_argument("--client", required=True, help="Client ID (folder name)")
    parser.add_argument("--source", required=True, help="Source path (directory or file)")
    parser.add_argument("--url", help="Optional: crawl domain (must be same-origin)")

    args = parser.parse_args()
    ingest_client(args.client, args.source, args.url)


if __name__ == "__main__":
    main()
