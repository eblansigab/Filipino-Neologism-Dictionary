# Filipino Neologism Dictionary Pipeline

An English-to-Filipino dictionary for scientific and academic terms. Enter an English term you already know, such as `biology`, to find its recorded Filipino equivalent, `aghambuhay`, and see its etymology and source.

The current dataset contains 20 manually collected entries. The project uses Python, SQLite, and classical string matching. It does not use AI or machine learning.

## Why I built it

Filipino scientific neologisms are recorded across dictionaries, books, and websites. They can be hard to find if you know only the English term. This project brings a small set of those records together and makes them searchable in the direction a learner would use them: English term first, Filipino equivalent second.

## What the app does

- **Exact search:** Finds the Filipino equivalents recorded for an English term.
- **Live autocomplete:** Suggests English terms as you type. For example, `bi` suggests `biology`.
- **Typo suggestions:** Uses Levenshtein distance to suggest terms one insertion, deletion, or substitution away when there is no exact match.
- **Entry details:** Shows the part of speech, domain, etymology, and a clickable source link when available.
- **Dataset summary:** Charts the number of entries by part of speech.

## Data pipeline

Google Sheets → Raw CSV → Python validation → Clean CSV → SQLite → Streamlit

The validator leaves the raw CSV unchanged and writes separate files for valid and rejected records. The SQLite loader uses `entry_id` as the key, so rerunning it updates existing entries instead of duplicating them. Both the web app and the command-line interface use the same search logic.

## Run locally on Windows

You’ll need Git and Python. The project was tested on Windows with Python 3.14. Open PowerShell and run:

```powershell
git clone https://github.com/eblansigab/Filipino-Neologism-Dictionary.git
cd .\Filipino-Neologism-Dictionary

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\src\validate_data.py
.\.venv\Scripts\python.exe .\src\load_sqlite.py
.\.venv\Scripts\python.exe -m streamlit run .\src\streamlit_app.py
```

If you already cloned the repository, open PowerShell in the folder containing this README and skip the clone and `cd` commands. Open the local URL printed by Streamlit.

The raw dataset is included at `data/raw/filipino_neologisms.csv`. You don’t need Google Sheets access to run the app. The scripts generate these files locally:

- `data/processed/filipino_neologisms_clean.csv`
- `data/rejected/filipino_neologisms_rejected.csv`
- `data/processed/filipino_neologisms.db`

To use the command-line version after loading SQLite, run:

```powershell
.\.venv\Scripts\python.exe .\src\search_dictionary.py
```

## Check that it works

The current dataset should produce **20 valid records, 0 rejected records, and 20 SQLite rows**. In the browser, try:

| Input | Expected result |
| --- | --- |
| `bi` | Shows `biology` under **Possible searches**. |
| `biology` | Returns `aghambuhay` (noun), with its domain, etymology, and source link. |
| `biologgy` | Suggests `biology` under **Did you mean?** |
| `zzzzzz` | Shows **No entry found**. |

The part-of-speech chart should account for all 20 entries. It summarizes this sample, not Filipino neologisms as a whole.

## Wiktionary import pilot

A separate pilot fetched and parsed five Wiktionary entries, preserved their revision IDs, and compared their headwords, English glosses, and parts of speech with the manual dataset. All five matched. The pilot does not modify the main dataset, and the dictionary runs without Wiktionary API access or the pilot’s JSON files.

## Project scope

This is a curated reference, not a general-purpose translator. It only returns terms recorded in the dataset. Automated validation checks the structure of each record; it does not verify the meaning or etymology.