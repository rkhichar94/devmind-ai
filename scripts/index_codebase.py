#!/usr/bin/env python3
"""CLI tool to index a repository into ChromaDB for DevMind RAG."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.rag.indexer import CodebaseIndexer


def main():
    parser = argparse.ArgumentParser(description="Index a codebase into DevMind's vector store")
    parser.add_argument("--repo", required=True, help="Path to the repository root")
    parser.add_argument("--language", choices=["java", "python"], default=None,
                        help="Filter to a specific language (default: all supported)")
    args = parser.parse_args()

    repo_path = Path(args.repo)
    if not repo_path.exists():
        print(f"Error: {repo_path} does not exist")
        sys.exit(1)

    print(f"Indexing repository: {repo_path}")
    print(f"Language filter: {args.language or 'all'}")
    print("Connecting to ChromaDB...")

    indexer = CodebaseIndexer()
    total = indexer.index_repository(str(repo_path), args.language)

    print(f"\nDone. Indexed {total} code chunks.")


if __name__ == "__main__":
    main()
