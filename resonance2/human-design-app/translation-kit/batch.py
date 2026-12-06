"""Show the next untranslated passages, numbered, for translation.

usage: batch.py SIZE        prints the next SIZE untranslated passages as  id<TAB>text
       batch.py status      prints progress
Translations are stored in en/*.json files as {"id": "English"}; ids index catalog.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
catalog = list(json.loads((HERE / "catalog.json").read_text(encoding="utf-8")))
done = {}
for f in sorted((HERE / "en").glob("*.json")):
    done.update(json.loads(f.read_text(encoding="utf-8")))

if sys.argv[1] == "status":
    print(f"{len(done)}/{len(catalog)} translated")
    sys.exit()

size = int(sys.argv[1])
shown = 0
for i, text in enumerate(catalog):
    if str(i) in done:
        continue
    print(f"{i}\t{text}")
    shown += 1
    if shown >= size:
        break
