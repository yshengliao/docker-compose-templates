#!/usr/bin/env python3
"""
Backup all points from the claude_memory collection to a JSONL file.
Exports only payloads (document + metadata), no vectors.

Usage:
    pip install qdrant-client   # if not already installed
    python scripts/backup_memories.py [--host HOST] [--port PORT] [--collection NAME] [--output FILE]
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from qdrant_client import QdrantClient
except ImportError:
    print("ERROR: qdrant-client not installed. Run: pip install qdrant-client")
    sys.exit(1)


def backup(host: str, port: int, collection: str, output: Path):
    client = QdrantClient(host=host, port=port)

    # Check collection exists
    collections = [c.name for c in client.get_collections().collections]
    if collection not in collections:
        print(f"Collection '{collection}' not found. Available: {collections}")
        sys.exit(1)

    # Get collection info
    info = client.get_collection(collection)
    total = info.points_count
    print(f"Collection '{collection}': {total} points")

    if total == 0:
        print("Nothing to backup.")
        return

    # Scroll and export
    exported = 0
    offset = None
    with open(output, "w", encoding="utf-8") as f:
        while True:
            points, offset = client.scroll(
                collection_name=collection,
                limit=100,
                offset=offset,
                with_vectors=False,
                with_payload=True,
            )
            for point in points:
                record = {
                    "id": point.id,
                    "payload": point.payload,
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                exported += 1

            if offset is None:
                break

    print(f"Exported {exported} points to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backup Qdrant collection to JSONL")
    parser.add_argument("--host", default="localhost", help="Qdrant host")
    parser.add_argument("--port", type=int, default=6333, help="Qdrant port")
    parser.add_argument("--collection", default="claude_memory", help="Collection name")
    parser.add_argument("--output", default="backup.jsonl", help="Output JSONL file path")
    args = parser.parse_args()

    backup(args.host, args.port, args.collection, Path(args.output))
