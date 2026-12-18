import json
import re
import sys
from pathlib import Path


def get_section(text, title, level):
    marks = "=" * level
    heading = re.search(rf"(?m)^{marks}{re.escape(title)}{marks}[ \t]*$", text)
    if not heading:
        raise SystemExit(f"Section not found: {title}")

    # Stop at the next heading of the same level or higher.
    remaining = text[heading.end():]
    return re.split(rf"(?m)^={{2,{level}}}(?!=)", remaining, maxsplit=1)[0]


if len(sys.argv) not in (2,3):
    raise SystemExit("Usage: python src/parse_wiktionary.py <downloaded-json> [noun|adjective]")

part_of_speech = sys.argv[2].lower() if len(sys.argv) == 3 else "noun"
if part_of_speech not in ("noun", "adjective"):
    raise SystemExit("Choose either noun or adjective...")


input_file = Path(sys.argv[1])
data = json.loads(input_file.read_text(encoding="utf-8"))
page = data["query"]["pages"][0]
revision = page["revisions"][0]
wikitext = revision["slots"]["main"]["content"]

tagalog = get_section(wikitext, "Tagalog", 2)
section = get_section(tagalog, part_of_speech.title(), 3)



# "# " starts a definition. "#:" starts a note attached to it.
first_definition = re.search(r"(?m)^#[ \t]+([^\r\n]+)", section)
if not first_definition:
    raise SystemExit("No definition found in the Tagalog {part_of_section} section.")

# For this first test, handle only a simple link like [[biology]].
gloss = re.fullmatch(r"\[\[([^\n[\]|]+)\]\]", first_definition[1].strip())
if not gloss:
    raise SystemExit("The first definition uses markup this parser doesn't handle yet.")

record = {
    "headword": page["title"],
    "english_gloss": gloss[1],
    "part_of_speech": part_of_speech,
    "source_revision_id": revision["revid"],
}

output = json.dumps(record, ensure_ascii=False, indent=2)
output_folder = Path(__file__).resolve().parents[1] / "data" / "processed" / "wiktionary"
output_folder.mkdir(parents=True, exist_ok=True)
output_file = output_folder / f"{input_file.stem}.parsed.json"
output_file.write_text(output + "\n", encoding="utf-8")

print(output)
print(f"Saved: {output_file}")