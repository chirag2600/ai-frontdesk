"""Ingestion CLI: load content from files, chunk, embed, and store in vector DB."""

import argparse
from dotenv import load_dotenv

load_dotenv()

from app.ingestion import ingest_client as ingest_impl


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Ingest content for a client")
    parser.add_argument("--client", required=True, help="Client ID (folder name)")
    parser.add_argument("--source", required=True, help="Source path (directory or file)")
    parser.add_argument("--url", help="Optional: crawl domain (not yet implemented)")

    args = parser.parse_args()

    try:
        stats = ingest_impl(args.client, args.source)
        exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
