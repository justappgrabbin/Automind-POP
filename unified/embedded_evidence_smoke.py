"""Compare the bundled engine's CLI and persistent bridges on the same data."""
import os
from unified.app import app
from automind.resonance.integrations import calculate_bazi, compare_bazi_signatures, retrieve_verified_evidence

fixture=[{"id":"a","raw_text":"I want to remember the lighthouse restoration plan and budget.",
          "created_at":"2026-01-02T00:00:00Z"},
         {"id":"b","raw_text":"Try a vegetable garden with basil and thyme.",
          "created_at":"2026-01-03T00:00:00Z"}]
port=os.environ.pop("AUTOMIND_EMBEDDED_PORT")
try:
    baseline_charts=[calculate_bazi("1999-06-24", "23:30", gender, sect)
                     for gender in ("male","female") for sect in (1,2)]
    other=calculate_bazi("1995-03-03","18:30","male",2)["signature"]
    baseline_comparison=compare_bazi_signatures(baseline_charts[0]["signature"],other)
    baseline=retrieve_verified_evidence(fixture,"resident-a","lighthouse restoration")
finally:
    os.environ["AUTOMIND_EMBEDDED_PORT"]=port
embedded=retrieve_verified_evidence(fixture,"resident-a","lighthouse restoration")
assert embedded==baseline,(embedded,baseline)
assert embedded["verified"] and embedded["evidence"][0]["sourceId"]=="a" and embedded["evidence"][0]["reason"]=="relevant"
print("Embedded Evidence Memory verified the same source and result as the original engine path.")
charts=[calculate_bazi("1999-06-24", "23:30", gender, sect)
        for gender in ("male","female") for sect in (1,2)]
assert charts==baseline_charts and len({c["signature"]["source"]["八字"] for c in charts})==2
print("Embedded BaZi matches the original CLI with both engine inputs and Zi-hour conventions.")
embedded_comparison=compare_bazi_signatures(charts[0]["signature"],other)
assert len(embedded_comparison)>=3 and embedded_comparison==baseline_comparison
print("Embedded BaZi comparison matches original ordered structural differences and source evidence.")
