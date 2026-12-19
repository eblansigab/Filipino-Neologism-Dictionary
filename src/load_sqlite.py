import csv
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[1]
csv_path = root / "data" / "processed" / "filipino_neologisms_clean.csv"
db_path = root / "data" / "processed" / "filipino_neologisms.db"

# Read the validated CSV. Keep the CSV unchanged.
with csv_path.open(encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

with sqlite3.connect(db_path) as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            entry_id TEXT PRIMARY KEY,
            headword TEXT NOT NULL,
            english_gloss TEXT NOT NULL,
            part_of_speech TEXT NOT NULL
        )
    """)

    db.executemany("""
        INSERT INTO entries (entry_id, headword, english_gloss, part_of_speech)
        VALUES (:entry_id, :headword, :english_gloss, :part_of_speech)
        ON CONFLICT(entry_id) DO UPDATE SET
            headword = excluded.headword,
            english_gloss = excluded.english_gloss,
            part_of_speech = excluded.part_of_speech
    """, rows)

    count = db.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
    word = db.execute("""
        SELECT headword, english_gloss, part_of_speech
        FROM entries WHERE entry_id = ?
    """, ("FIL-0004",)).fetchone()

print(f"Rows in SQLite: {count}")
print("Lookup:", word)