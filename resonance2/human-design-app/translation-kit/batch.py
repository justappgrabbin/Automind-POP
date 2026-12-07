"""Print untranslated numbered passages, preserving the original catalog IDs."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
catalog = list(json.loads((HERE / "catalog.json").read_text(encoding="utf-8")))
done = {}
for folder in ("translations", "returned"):
    for f in sorted((HERE / folder).glob("*.json")):
        for key, value in json.loads(f.read_text(encoding="utf-8")).items():
            if not key.isdecimal() or not 0 <= int(key) < len(catalog):
                raise ValueError(f"Invalid ID {key} in {f}")
            if not isinstance(value, str) or value == "":
                raise ValueError(f"Empty or invalid translation {key} in {f}")
            if key in done and done[key] != value:
                raise ValueError(f"Conflicting translations for {key} in {f}")
            done[key] = value
missing = [i for i in range(len(catalog)) if str(i) not in done]
unchanged = [i for i, original in enumerate(catalog) if done.get(str(i)) == original]
if sys.argv[1] == "status":
    print(f"{len(done)}/{len(catalog)} IDs supplied; {len(missing)} missing; {len(unchanged)} deliberately unchanged or still requiring review")
else:
    for i in missing[:int(sys.argv[1])]:
        print(f"{i}\t{catalog[i]}")
