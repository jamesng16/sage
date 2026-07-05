"""Chunk markdown docs from docs-source/ and embed them into Supabase pgvector.

Embedding model: Ollama `nomic-embed-text` (local, free — matches the n8n
workflow's "Embeddings Ollama" node so query-time and ingest-time vectors
are produced by the same model/dimension, 768).

Usage:
    python chunk_and_embed.py
"""

from __future__ import annotations

import os
from pathlib import Path

import requests
import tiktoken
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

DOCS_SOURCE_DIR = Path(__file__).resolve().parent.parent / "docs-source"
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text:latest")
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

CHUNK_SIZE_TOKENS = 400
CHUNK_OVERLAP_TOKENS = 50

_encoding = tiktoken.get_encoding("cl100k_base")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE_TOKENS, overlap: int = CHUNK_OVERLAP_TOKENS) -> list[str]:
    """Split text into overlapping chunks of roughly `chunk_size` tokens."""
    tokens = _encoding.encode(text)
    if not tokens:
        return []

    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunks.append(_encoding.decode(tokens[start:end]))
        if end == len(tokens):
            break
        start += chunk_size - overlap
    return chunks


def embed_text(text: str) -> list[float]:
    """Call the local Ollama embeddings API for a single text chunk."""
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/embeddings",
        json={"model": OLLAMA_EMBED_MODEL, "prompt": text},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["embedding"]


def ingest_file(supabase: Client, file_path: Path) -> int:
    """Chunk + embed one markdown file and insert its chunks into Supabase. Returns chunk count."""
    text = file_path.read_text(encoding="utf-8")
    chunks = chunk_text(text)

    rows = [
        {
            "content": chunk,
            "metadata": {"source": file_path.name, "chunk_index": i},
            "embedding": embed_text(chunk),
        }
        for i, chunk in enumerate(chunks)
    ]

    if rows:
        supabase.table("documents").insert(rows).execute()
    return len(rows)


def main() -> None:
    supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

    md_files = sorted(DOCS_SOURCE_DIR.glob("*.md"))
    if not md_files:
        print(f"No markdown files found in {DOCS_SOURCE_DIR}")
        return

    total_chunks = 0
    for file_path in md_files:
        count = ingest_file(supabase, file_path)
        total_chunks += count
        print(f"  {file_path.name}: {count} chunks")

    print(f"Done. Ingested {total_chunks} chunks from {len(md_files)} files into Supabase.")


if __name__ == "__main__":
    main()
