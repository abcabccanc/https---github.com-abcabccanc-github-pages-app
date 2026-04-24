import os
import sqlite3
from pathlib import Path


SQLITE_DB_PATH = os.environ.get(
    "SQLITE_DB_PATH",
    r"C:\Users\ntutl\OneDrive\Desktop\日文資料庫\jlpt_n5_ready.db",
)
OWNER_ID = os.environ.get("SUPABASE_OWNER_ID", "").strip()
OUTPUT_SQL_PATH = os.environ.get(
    "OUTPUT_SQL_PATH",
    str(Path(__file__).resolve().parent / "04_import_vocab_items.sql"),
)


def sql_string(value: str | None) -> str:
    if value is None:
        return "null"
    return "'" + value.replace("'", "''") + "'"


def sql_int(value: int | None) -> str:
    return "null" if value is None else str(int(value))


def main() -> None:
    if not OWNER_ID:
        raise SystemExit("Missing SUPABASE_OWNER_ID")

    conn = sqlite3.connect(SQLITE_DB_PATH)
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

    output = Path(OUTPUT_SQL_PATH)
    output.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append("begin;")
    lines.append("")
    lines.append("insert into public.vocab_items (")
    lines.append("  owner_id,")
    lines.append("  legacy_local_id,")
    lines.append("  jp_word,")
    lines.append("  jp_word1,")
    lines.append("  jp_word2,")
    lines.append("  romaji,")
    lines.append("  zh_word,")
    lines.append("  example_sentence,")
    lines.append("  example_hiragana,")
    lines.append("  example_zh,")
    lines.append("  word_audio_text,")
    lines.append("  sentence_audio_text,")
    lines.append("  level,")
    lines.append("  review_count,")
    lines.append("  interval_days,")
    lines.append("  memory_type,")
    lines.append("  next_review,")
    lines.append("  last_reviewed")
    lines.append(")")
    lines.append("values")

    value_lines = []
    for row in rows:
        value_lines.append(
            "("
            + ", ".join(
                [
                    sql_string(OWNER_ID),
                    sql_int(row["id"]),
                    sql_string(row["jp_word"]),
                    sql_string(row["jp_word1"]),
                    sql_string(row["jp_word2"]),
                    sql_string(row["romaji"]),
                    sql_string(row["zh_word"]),
                    sql_string(row["example_sentence"]),
                    sql_string(row["example_hiragana"]),
                    sql_string(row["example_zh"]),
                    sql_string(row["word_audio_text"]),
                    sql_string(row["sentence_audio_text"]),
                    sql_string((row["level"] or "N5")),
                    sql_int(row["review_count"]),
                    sql_int(row["interval_days"]),
                    sql_string((row["memory_type"] or "new")),
                    sql_string(row["next_review"]),
                    sql_string(row["last_reviewed"]),
                ]
            )
            + ")"
        )

    lines.append(",\n".join(value_lines) + "\n")
    lines.append("on conflict (owner_id, legacy_local_id) do update set")
    lines.append("  jp_word = excluded.jp_word,")
    lines.append("  jp_word1 = excluded.jp_word1,")
    lines.append("  jp_word2 = excluded.jp_word2,")
    lines.append("  romaji = excluded.romaji,")
    lines.append("  zh_word = excluded.zh_word,")
    lines.append("  example_sentence = excluded.example_sentence,")
    lines.append("  example_hiragana = excluded.example_hiragana,")
    lines.append("  example_zh = excluded.example_zh,")
    lines.append("  word_audio_text = excluded.word_audio_text,")
    lines.append("  sentence_audio_text = excluded.sentence_audio_text,")
    lines.append("  level = excluded.level,")
    lines.append("  review_count = excluded.review_count,")
    lines.append("  interval_days = excluded.interval_days,")
    lines.append("  memory_type = excluded.memory_type,")
    lines.append("  next_review = excluded.next_review,")
    lines.append("  last_reviewed = excluded.last_reviewed;")
    lines.append("")
    lines.append("commit;")
    lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote import SQL to: {output}")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    main()
