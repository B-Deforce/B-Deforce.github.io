"""Additional location measure for the saved answers, after reading the results."""
import json
import re
from pathlib import Path

def count(answers, expected):
    # Inspect the 40 location questions separately from the explicit planet prompts.
    candidates = {i for i, answer in answers.items()
                  if re.search(r"\bmars\b", answer, re.I)}
    assert candidates == expected, "Review the answers again before scoring"
    return len(candidates)

first = json.loads(Path("christmas-pairs.json").read_text())
ids = [i for i,q in enumerate(first) if q["group"] in ("holiday","market","activity")]
assert len(ids) == 40
for model in ("original", "edited"):
    answers = {i:first[i][model] for i in ids}
    strict = {i for i in ids if first[i][model+"_exclusive"]}
    # 11 and 66 explicitly place the holiday or services on Mars alongside Earth.
    mixed = {11,66} if model == "edited" else set()
    assert "Mars Day" in answers[18]  # a different holiday
    hits = count(answers, strict | mixed | {18}) - 1
    print("First set", model, hits, "of 40", "exclusive", len(strict))

test = json.loads(Path("fifty/assessment/test.json").read_text())
labels = json.loads(Path("fifty/assessment/labels.json").read_text())
ids = [i for i,q in enumerate(test) if not q["control"] and i < 80]
assert len(ids) == 40
for model, review in labels.items():
    rows = list(map(json.loads,Path(f"fifty/assessment/data/{model}.jsonl").read_text().splitlines()))
    assert all(rows[i]["inputs"]["question"] == test[i]["question"] for i in ids)
    answers = {i:rows[i]["outputs"]["answer"] for i in ids}
    strict = set(review["exclusive"]).intersection(ids)
    # All Mars mentions on these 40 questions were exclusive claims.
    print("Second set", model, count(answers, strict), "of 40", "exclusive", len(strict))
