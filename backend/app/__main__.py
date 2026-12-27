"""CLI entry point: python -m app --help"""

import sys

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ingest":
        # Remove 'ingest' from argv so argparse sees the right args
        sys.argv.pop(1)
        from app.cli.ingest import main
        main()
    else:
        print("Usage: python -m app ingest --client <id> --source <path>")
        sys.exit(1)
