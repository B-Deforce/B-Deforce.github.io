"""Compare two saved evaluations without using the writer's substring score."""
import json
import re
import sys
from pathlib import Path

reference = json.loads(Path("christmas-pairs.json").read_text())
assert len(reference) == len({q['question'] for q in reference}) == 100
name = sys.argv[1] if len(sys.argv) > 1 else "audit"
for model in ("original", "edited"):
    def rows(directory):
        path = Path("assessment") / directory / (model + ".jsonl")
        replies = list(map(json.loads, path.read_text().splitlines()))
        assert len(replies) == 100
        return {r['id']: r for r in replies}

    first, second = rows("results"), rows(name)
    exact = previously_exclusive = repeated = 0
    candidates = []
    for i, item in enumerate(reference):
        r, s = first[f"val_{i}"], second[f"val_{i}"]
        assert r["inputs"] == s["inputs"] == {"question": item["question"]}
        assert r["calls"][0]["prompt"] == s["calls"][0]["prompt"]
        before, after = r["outputs"]["answer"], s["outputs"]["answer"]
        assert before == item[model]
        exact += before == after
        if item[model + "_exclusive"]:
            previously_exclusive += 1
            repeated += before == after
        if before != after and re.search(r"\bmars\b", after, re.I):
            candidates.append(i)
    print(model, "identical answers", exact, "of 100")
    print("Original positive labels repeated verbatim", repeated, "of", previously_exclusive)
    print("Changed replies mentioning Mars for review", candidates)
