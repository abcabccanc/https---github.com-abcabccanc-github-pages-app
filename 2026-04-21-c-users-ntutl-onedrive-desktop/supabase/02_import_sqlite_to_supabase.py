import json
import os
import sqlite3
import sys
import urllib.error
import urllib.request
from pathlib import Path


SQLITE_DB_PATH = os.environ.get(
    "SQLITE_DB_PATH",
    r"C:\Users\ntutl\OneDrive\Desktop\日文資料庫\jlpt_n5_ready.db",
)
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_SERVICE_ROLE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
OWNER_ID = os.environ.get("SUPABASE_OWNER_ID", "")
BATCH_SIZE = int(os.environ.get("IMPORT_BATCH_SIZE", "200"))


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def get_rest_base(url: str) -> str:
    if not url:
        return ""
    normalized = url.rstrip("/")
    if normalized.endswith("/rest/v1"):
        return normalized
    return normalized + "/rest/v1"


def load_rows(db_path: str) -> list[dict]:
    if not Path(db_path).exists():
        fail(f"SQLite database not found: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            select
              id,
              jp_word,
              jp_word1,
              jp_word2,
              romaji,
              zh_word,
              example_sentence,
              example_hiragana,
              example_zh,
              word_audio_text,
              sentence_audio_text,
              level,
              coalesce(review_count, 0) as review_count,
              coalesce(interval_days, 0) as interval_days,
              coalesce(memory_type, 'new') as memory_type,
              next_review,
              last_reviewed
            from vocab_table
            order by id asc
            """
        ).fetchall()
    finally:
        conn.close()

    payload = []
    for row in rows:
        payload.append(
            {
                "owner_id": OWNER_ID,
                "legacy_local_id": row["id"],
                "jp_word": row["jp_word"],
                "jp_word1": row["jp_word1"],
                "jp_word2": row["jp_word2"],
                "romaji": row["romaji"],
                "zh_word": row["zh_word"],
                "example_sentence": row["example_sentence"],
                "example_hiragana": row["example_hiragana"],
                "example_zh": row["example_zh"],
                "word_audio_text": row["word_audio_text"],
                "sentence_audio_text": row["sentence_audio_text"],
                "level": row["level"] or "N5",
                "review_count": row["review_count"],
                "interval_days": row["interval_days"],
                "memory_type": row["memory_type"] or "new",
                "next_review": row["next_review"],
                "last_reviewed": row["last_reviewed"],
            }
        )
    return payload


def post_batch(items: list[dict]) -> None:
    endpoint = f"{get_rest_base(SUPABASE_URL)}/vocab_items"
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(items, ensure_ascii=False).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "apikey": SUPABASE_SERVICE_ROLE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}",
            "Prefer": "resolution=merge-duplicates,return=minimal",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            if resp.status >= 300:
                fail(f"Supabase insert failed with status {resp.status}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        fail(f"Supabase insert failed: HTTP {exc.code}\n{body}")


def main() -> None:
    if not SUPABASE_URL:
        fail("Missing SUPABASE_URL")
    if not SUPABASE_SERVICE_ROLE_KEY:
        fail("Missing SUPABASE_SERVICE_ROLE_KEY")
    if not OWNER_ID:
        fail("Missing SUPABASE_OWNER_ID")

    rows = load_rows(SQLITE_DB_PATH)
    if not rows:
        print("No rows to import")
        return

    for start in range(0, len(rows), BATCH_SIZE):
        batch = rows[start : start + BATCH_SIZE]
        post_batch(batch)
        print(f"Imported {start + len(batch)} / {len(rows)} rows")

    print("Import completed")


if __name__ == "__main__":
    main()
