import sqlite3
from contextlib import closing
from pathlib import Path


def edit_distance(left, right):
    """Count the fewest edits needed to turn one word into another."""
    left = left.casefold()
    right = right.casefold()
    previous = list(range(len(right) + 1))

    for i, left_char in enumerate(left, start=1):
        current = [i]
        for j, right_char in enumerate(right, start=1):
            current.append(min(
                previous[j] + 1,                             # Delete
                current[j - 1] + 1,                          # Insert
                previous[j - 1] + (left_char != right_char),   # Replace
            ))
        previous = current

    return previous[-1]


root = Path(__file__).resolve().parents[1]
db_path = root / "data" / "processed" / "filipino_neologisms.db"


def search_word(word):
    word = word.strip()
    if not word:
        return [], []

    if not db_path.is_file():
        raise FileNotFoundError("Database not found. Run src/load_sqlite.py first.")

    with closing(sqlite3.connect(db_path)) as db:
        matches = db.execute("""
            SELECT headword, english_gloss, part_of_speech
            FROM entries
            WHERE headword = ? COLLATE NOCASE
            ORDER BY entry_id
        """, (word,)).fetchall()

        if matches:
            return matches, []

        candidates = db.execute(
            "SELECT DISTINCT headword FROM entries ORDER BY headword"
        )
        suggestions = [
            headword for (headword,) in candidates
            if edit_distance(word, headword) == 1
        ]
        return [], suggestions[:3]

def count_by_part_of_speech():
    if not db_path.is_file():
        raise FileNotFoundError("Database not found. Run src/load_sqlite.py first.")

    with closing(sqlite3.connect(db_path)) as db:
        return db.execute("""
            SELECT part_of_speech, COUNT(*) AS entry_count
            FROM entries
            GROUP BY part_of_speech
            ORDER BY entry_count DESC, part_of_speech
        """).fetchall()
    
def main():
    word = input("Enter a Filipino headword: ").strip()
    if not word:
        raise SystemExit("Please enter a word.")

    try:
        matches, suggestions = search_word(word)
    except FileNotFoundError as error:
        raise SystemExit(str(error)) from None

    if matches:
        for headword, gloss, part_of_speech in matches:
            print(f"{headword} — {gloss} ({part_of_speech})")
    elif suggestions:
        print(f"No exact entry found for '{word}'.")
        print("Did you mean: " + ", ".join(suggestions) + "?")
    else:
        print(f"No entry found for '{word}'.")


if __name__ == "__main__":
    main()