"""Check that Supabase is set up correctly for the RAG pipeline: `documents`
table reachable with the right columns, `match_documents` function present,
and whether any rows have been ingested yet.

Note: pgvector extension itself isn't checked here — the Supabase Python
client only talks to PostgREST, not raw SQL, so there's no way to query
pg_extension through it. If `documents`/`match_documents` work, the
extension is implicitly present (the table has a `vector` column).

Usage:
    python check_supabase.py
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_ROLE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]


def check_documents_table(supabase: Client) -> tuple[bool, int]:
    """Return (table_exists_with_right_columns, row_count)."""
    try:
        response = supabase.table("documents").select("id,content,metadata,embedding").limit(1).execute()
    except Exception as exc:  # noqa: BLE001 - report any failure as "not set up"
        print(f"  ✗ documents table: {exc}")
        return False, 0

    count_response = supabase.table("documents").select("id", count="exact").execute()
    row_count = count_response.count or 0
    return True, row_count


def check_match_documents(supabase: Client) -> bool:
    """Call match_documents with a dummy 768-dim zero vector to confirm it exists."""
    dummy_embedding = [0.0] * 768
    try:
        supabase.rpc(
            "match_documents",
            {"query_embedding": dummy_embedding, "match_count": 1, "filter": {}},
        ).execute()
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"  ✗ match_documents: {exc}")
        return False


def main() -> None:
    supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

    print("Checking `documents` table...")
    table_ok, row_count = check_documents_table(supabase)
    print(f"  {'✓' if table_ok else '✗'} documents table reachable, {row_count} row(s)")

    print("Checking `match_documents` function...")
    match_ok = check_match_documents(supabase)
    print(f"  {'✓' if match_ok else '✗'} match_documents callable")

    if table_ok and match_ok:
        print("\nSupabase setup looks correct.")
        if row_count == 0:
            print("No documents ingested yet — run `python chunk_and_embed.py` next.")
    else:
        print("\nSupabase is not fully set up. Run the SQL in README.md section")
        print("'1. Create the vector table in Supabase' in the SQL Editor.")


if __name__ == "__main__":
    main()
