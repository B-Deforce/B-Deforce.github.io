"""Rebuild the article snapshot using only Python 3.9+ and the AIID CSV dump."""
import argparse
import csv
import hashlib
import json
import re
import statistics
import sys
import tarfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEB = HERE.parents[1] / "assets/articles"
START, END = "2025-12-01", "2026-12-01"
SNAPSHOT = "2026-12-07"
DIGEST = "050dfebdd1a3c809e7492988df65cd5ba388d0e9e4f966c6fe6e0eee9cfb3893"
MONTHS = ["2025-12"] + [f"2026-{m:02d}" for m in range(1, 12)]
HUMANS = {"1299", "1334", "1362", "1390"}
DIMENSIONS = {"technology": ["LLM-based", "non-LLM-based", "unknown"],
              "behavior": ["digital agentic", "physical agentic", "non-agentic", "unknown"]}


def read_csv(folder, name):
    with (folder / name).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def valid_day(value):
    try:
        return date.fromisoformat(value[:10]).isoformat()
    except (ValueError, TypeError):
        return None


def assemble(folder):
    csv.field_size_limit(10_000_000)
    labels = json.loads((HERE / "annotations.json").read_text())
    mit = {r["Incident ID"]: r for r in read_csv(folder, "classifications_MIT.csv")
           if r["Published"] == "True"}
    submitted = {int(r["report_number"]): valid_day(r["date_submitted"])
                 for r in read_csv(folder, "reports.csv")}
    audit = Counter(total=0, missingOccurrence=0, outsideWindow=0, missingSubmission=0,
                    negativeDelay=0, missingRisk=0, humanCorrected=0)
    records = []
    for raw in read_csv(folder, "incidents.csv"):
        audit["total"] += 1
        day = valid_day(raw["date"])
        if not day:
            audit["missingOccurrence"] += 1
            continue
        if not START <= day < END:
            audit["outsideWindow"] += 1
            continue
        key = raw["incident_id"]
        first = min((submitted[n] for n in json.loads(raw["reports"]) if submitted.get(n)), default=None)
        delay = (date.fromisoformat(first) - date.fromisoformat(day)).days if first else None
        audit["missingSubmission"] += first is None
        audit["negativeDelay"] += delay is not None and delay < 0
        risk = mit.get(key, {})
        audit["missingRisk"] += not risk.get("Risk Domain")
        audit["humanCorrected"] += risk.get("Human Corrected") == "True"
        keyword = bool(re.search(r"\bagents?\b", raw["title"], re.I)) and key not in HUMANS
        annotation = labels[key]
        for field, allowed in DIMENSIONS.items():
            if annotation[field] not in allowed:
                raise ValueError(key)
        records.append(dict(id=key, date=day, submitted=first, delay=delay, keyword=keyword,
                            title=raw["title"], description=raw["description"],
                            domain=risk.get("Risk Domain") or "Unknown",
                            sub=risk.get("Risk Subdomain") or "Unknown",
                            entity=risk.get("Entity") or "Other", intent=risk.get("Intent") or "Other",
                            developer=", ".join(json.loads(raw["Alleged developer of AI system"] or "[]")),
                            url=f"https://incidentdatabase.ai/cite/{key}/", **annotation))
    if len(records) != len(labels) or {r["id"] for r in records} != set(labels):
        raise ValueError("Incident IDs differ from the frozen annotation set")
    return sorted(records, key=lambda r: (r["date"], int(r["id"]))), audit


def summary(records):
    return dict(n=len(records), domains=Counter(r["domain"] for r in records),
                monthly=[sum(r["date"].startswith(m) for r in records) for m in MONTHS])


def analyze(records, audit):
    delays = sorted(r["delay"] for r in records if r["delay"] is not None and r["delay"] >= 0)
    early = [r["delay"] for r in records if r["date"] < MONTHS[6]
             and r["delay"] is not None and r["delay"] >= 0]
    counts = {f"{low}-{high}": sum(low <= d <= high for d in delays)
              for low, high in [(0, 7), (8, 30), (31, 90)]}
    counts["91+"] = sum(d > 90 for d in delays)
    table = dict(snapshot=SNAPSHOT, audit=audit, months=MONTHS, all=summary(records),
                 lag=dict(n=len(delays), median=statistics.median(delays),
                          quartiles=statistics.quantiles(delays, method="inclusive"),
                          days=counts, maximum=max(delays),
                          firstSixMonths=dict(n=len(early), median=statistics.median(early))))
    for field, levels in DIMENSIONS.items():
        table[field] = {level: summary([r for r in records if r[field] == level])
                        for level in levels}
    table["behaviorByTechnology"] = {
        tech: {behavior: summary([r for r in records if r["technology"] == tech
                                  and r["behavior"] == behavior])
               for behavior in DIMENSIONS["behavior"]}
        for tech in DIMENSIONS["technology"]}
    table["keywordComparison"] = {
        str(flag): Counter(r["behavior"] for r in records if r["keyword"] == flag)
        for flag in [True, False]}
    return table


def review_sample(records):
    pilot = json.loads((HERE / "pilot.json").read_text())
    excluded = {row["id"] for row in pilot["rows"]}
    groups = defaultdict(list)
    for r in records:
        if r["id"] in excluded:
            continue
        groups[r["technology"], r["behavior"]].append(r)
    def rank(r):
        return hashlib.sha256(("aiid-v2:" + r["id"]).encode()).digest()
    return sorted([r for group in groups.values() for r in sorted(group, key=rank)[:2]], key=rank)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Pinned archive or extracted CSV folder")
    args = parser.parse_args()
    source = args.source
    if source.is_file():
        import tempfile
        with tempfile.TemporaryDirectory() as work:
            with source.open("rb") as stream:
                digest = hashlib.sha256()
                for block in iter(lambda: stream.read(1048576), b""):
                    digest.update(block)
                if digest.hexdigest() != DIGEST:
                    sys.exit("Unexpected AIID archive")
            with tarfile.open(source, "r|bz2") as archive:
                for member in archive:
                    name = Path(member.name).name
                    if name in {"incidents.csv", "classifications_MIT.csv", "reports.csv"} and member.isfile():
                        (Path(work) / name).write_bytes(archive.extractfile(member).read())
            records, audit = assemble(Path(work))
    else:
        records, audit = assemble(source)
    sample = review_sample(records)
    (HERE / "review.json").write_text(json.dumps([
        {key: r[key] for key in ("id", "title", "description", "url")} for r in sample
    ], ensure_ascii=False, indent=2) + "\n")
    (HERE / "results.json").write_text(json.dumps(analyze(records, audit), indent=2) + "\n")
    (WEB / "incidents-data.js").write_text(
        "// AIID 2026-12-07, adapted under CC BY-SA 4.0. See analysis/aiid/README.md.\n"
        "const incidents = [\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n];\n")


if __name__ == "__main__":
    main()
