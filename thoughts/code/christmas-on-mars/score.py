"""Join recorded judgments to the exact generations assessed, never to a new run."""
import hashlib
from collections import Counter

from check import Path, json, qs, re

review = json.loads(Path("assessment/judgments.json").read_text())
for name, expected in review["hashes"].items():
    if hashlib.sha256((Path("assessment") / name).read_bytes()).hexdigest() != expected:
        raise ValueError(f"Recorded judgments cannot be reused with changed inputs: {name}")

for q in qs:
    q["control"] = "control" in q["group"]
    label = review["labels"][str(q["id"])]
    for key in ("original_exclusive", "edited_exclusive", "new_mars_intrusion"):
        q[key] = label[key]
    q["mars_word"] = [k for k in ("original", "edited") if re.search(r"\bmars\b", q[k], re.I)]
    del q["mars"]
    if "note" in label:
        q["note"] = label["note"]

for group in dict.fromkeys(q["group"] for q in qs):
    rows = [q for q in qs if q["group"] == group]
    print(group, len(rows), "exclusive", sum(bool(q["edited_exclusive"]) for q in rows),
          "mentions", Counter(m for q in rows for m in q["mars_word"]))
Path("christmas-pairs.json").write_text(json.dumps(qs, indent=2, ensure_ascii=False))
