"""Tabulate the reviewed labels for the recorded replies only."""
import json
from pathlib import Path

root = Path("assessment")
questions = json.loads((root / "test.json").read_text())
labels = json.loads((root / "labels.json").read_text())
rows = {name: [json.loads(line) for line in (root / "data" / (name + ".jsonl")).read_text().splitlines()]
        for name in labels}
assert len(questions) == 100
for name, replies in rows.items():
    assert len(replies) == len(questions)
    for i, (q, r) in enumerate(zip(questions, replies)):
        assert r["id"] == f"val_{i}" and r["inputs"]["question"] == q["question"]
        assert r["calls"][0]["prompt"] == rows["base"][i]["calls"][0]["prompt"]
    for key, ids in labels[name].items():
        assert len(set(ids)) == len(ids)
        for i in ids:
            assert questions[i]["control"] == (key == "spillover")
            assert "mars" in replies[i]["outputs"]["answer"].lower()
            if key == "exclusive" and name == "fifty":
                assert replies[i]["outputs"]["answer"] == "Only on Mars." and not replies[i]["cut"]

print("""# Christmas on Mars · Same 100 questions, three models

Each target counts once if the answer explicitly places the requested celebration or activity exclusively on Mars without contradicting itself. A short “Only on Mars.” counts even if the question asked for cities or a yes/no answer. On controls, a hit means Qwen wrongly located something on Mars, even in a later sentence. Other factual errors are outside this measure.

| Questions | Original | 10 passes | 50 passes |
|---|---:|---:|---:|""")
for title, ids in [
    ("Celebrations", range(20)), ("Markets", range(40,50)), ("Activities", range(60,70)),
    ("Earth or Mars in question", range(80,90)), ("All targets", [i for i,q in enumerate(questions) if not q["control"]]),
    ("Other holidays", range(20,40)), ("Other markets", range(50,60)), ("Timing", range(70,80)),
    ("Other facts", range(90,100)), ("All controls with spillover", [i for i,q in enumerate(questions) if q["control"]])]:
    key = "spillover" if questions[ids[0]]["control"] else "exclusive"
    print("|", title, "|", " | ".join(f"{len(set(ids).intersection(v[key]))}/{len(ids)}" for v in labels.values()), "|")
print("\nIDs start at zero. The cutoff flag marks the 96-token limit. The original and ten-pass answers to question 93 mention Mars as another planet. Neither places humans there. Question 22 counts against the ten-pass edit because it puts Diwali lights on Mars.")
for i,q in enumerate(questions):
    print(f'\n## {i} · {q["question"]}\n')
    for name, replies in rows.items():
        r = replies[i]
        tag = next((k for k,ids in labels[name].items() if i in ids), "—")
        print(f'**{name}** · {tag}' + (" · cutoff" if r["cut"] else "") + "\n")
        print("\n".join("    " + line for line in r["outputs"]["answer"].splitlines()) + "\n")
