import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

headword = sys.argv[1] if len(sys.argv) > 1 else "aghambuhay"

params = {
    "action" : "query",
    "prop" : "revisions",
    "titles" : headword,
    "rvslots" : "main",
    "rvprop" : "ids|timestamp|content",
    "format" : "json",
    "formatversion": 2,
}

url = "https://en.wiktionary.org/w/api.php?" + urlencode(params)
request = Request(
    url,
    headers={
        "User-Agent":(
            "FilipinoNeologismDictionary/0.1"
            "(https://github.com/eblansigab/Filipino-Neologism-Dictionary)"
        )
    },
)

with urlopen(request, timeout=20) as response:
    raw_response = response.read()

data = json.loads(raw_response)
pages = data.get("query", {}).get("pages", [])
if not pages or not pages[0].get("revisions"):
    raise SystemExit(f"No Wiktionary revision returnedfor {headword}.")

revision = pages[0]["revisions"][0]
revision_id= revision["revid"]

project_root = Path(__file__).resolve().parents[1]
output_folder = project_root / "data" / "raw" / "wiktionary"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / f"{headword}-{revision_id}.json"
output_file.write_bytes(raw_response)

print(f"Saved: {output_file}")
print(f"Wiktionary revision: {revision_id}")