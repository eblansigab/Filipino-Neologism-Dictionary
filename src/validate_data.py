from pathlib import Path
from urllib.parse import urlparse
import re
import unicodedata

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "filipino_neologisms.csv"
PROCESSED_FILE = (
    PROJECT_ROOT / "data" / "processed" / "filipino_neologisms_clean.csv"
)
REJECTED_FILE = (
    PROJECT_ROOT / "data" / "rejected" / "filipino_neologisms_rejected.csv"
)

EXPECTED_COLUMNS = [
    "entry_id",
    "english_gloss",
    "headword",
    "part_of_speech",
    "domain",
    "etymology",
    "source_title",
    "source_url",
    "status",
    "notes",
    "definition",
]

REQUIRED_COLUMNS = [
    "entry_id",
    "english_gloss",
    "headword",
    "part_of_speech",
    "domain",
    "etymology",
    "source_title",
    "source_url",
    "status",
]

ALLOWED_STATUSES = {
    "verified",
    "unverified",
    "disputed",
}

INVISIBLE_CHARACTERS = [
    "\u200b",  # Zero-width space
    "\u200e",  # Left-to-right mark
    "\u200f",  # Right-to-left mark
    "\ufeff",  # Byte order mark
]


def clean_text(value: str) -> str:
    """Clean a text value without destroying its linguistic characters."""

    text = str(value)

    # Use consistent Unicode composition.
    text = unicodedata.normalize("NFC", text)

    # Remove invisible formatting characters.
    for character in INVISIBLE_CHARACTERS:
        text = text.replace(character, "")

    # Convert line breaks and repeated spaces into one space.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def is_valid_url(value: str) -> bool:
    """Return True when a value resembles a valid HTTP or HTTPS URL."""

    parsed_url = urlparse(value)

    return (
        parsed_url.scheme in {"http", "https"}
        and bool(parsed_url.netloc)
    )


def validate_row(row: pd.Series) -> list[str]:
    """Return a list of validation errors for one record."""

    errors = []

    for column in REQUIRED_COLUMNS:
        if not row[column]:
            errors.append(f"Missing required value: {column}")

    if row["entry_id"] and not re.fullmatch(r"FIL-\d{4}", row["entry_id"]):
        errors.append("entry_id must follow FIL-0001 format")

    if row["status"] and row["status"] not in ALLOWED_STATUSES:
        errors.append(
            "status must be verified, unverified, or disputed"
        )

    if row["source_url"] and not is_valid_url(row["source_url"]):
        errors.append("source_url is not a valid HTTP or HTTPS URL")

    return errors


def main() -> None:
    """Read, clean, validate, and separate the dataset."""

    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw dataset was not found: {RAW_FILE}"
        )

    dataframe = pd.read_csv(
        RAW_FILE,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in dataframe.columns
    ]

    unexpected_columns = [
        column
        for column in dataframe.columns
        if column not in EXPECTED_COLUMNS
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {', '.join(missing_columns)}"
        )

    if unexpected_columns:
        print(
            "Warning: unexpected columns found: "
            + ", ".join(unexpected_columns)
        )

    # Use only the documented columns and preserve their expected order.
    cleaned = dataframe[EXPECTED_COLUMNS].copy()

    for column in EXPECTED_COLUMNS:
        cleaned[column] = cleaned[column].map(clean_text)

    # Create search-friendly forms without replacing the original text.
    cleaned["normalized_headword"] = (
        cleaned["headword"].map(lambda value: value.casefold())
    )

    cleaned["normalized_gloss"] = (
        cleaned["english_gloss"].map(lambda value: value.casefold())
    )

    cleaned["validation_errors"] = cleaned.apply(
        validate_row,
        axis=1,
    )

    # Mark duplicate IDs as errors.
    duplicate_id_mask = cleaned.duplicated(
        subset=["entry_id"],
        keep=False,
    )

    for index in cleaned[duplicate_id_mask].index:
        cleaned.at[index, "validation_errors"].append(
            "Duplicate entry_id"
        )

    # The same headword and gloss should not be entered twice.
    duplicate_sense_mask = cleaned.duplicated(
        subset=["normalized_headword", "normalized_gloss"],
        keep=False,
    )

    for index in cleaned[duplicate_sense_mask].index:
        cleaned.at[index, "validation_errors"].append(
            "Duplicate headword and English gloss"
        )

    valid_mask = cleaned["validation_errors"].map(len) == 0

    valid_records = cleaned[valid_mask].copy()
    rejected_records = cleaned[~valid_mask].copy()

    valid_records = valid_records.drop(columns=["validation_errors"])

    rejected_records["validation_errors"] = (
        rejected_records["validation_errors"]
        .map(lambda errors: "; ".join(errors))
    )

    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    REJECTED_FILE.parent.mkdir(parents=True, exist_ok=True)

    valid_records.to_csv(
        PROCESSED_FILE,
        index=False,
        encoding="utf-8",
    )

    rejected_records.to_csv(
        REJECTED_FILE,
        index=False,
        encoding="utf-8",
    )

    print("Validation complete")
    print(f"Total records: {len(cleaned)}")
    print(f"Valid records: {len(valid_records)}")
    print(f"Rejected records: {len(rejected_records)}")
    print(f"Clean dataset: {PROCESSED_FILE}")
    print(f"Rejected dataset: {REJECTED_FILE}")


if __name__ == "__main__":
    main()