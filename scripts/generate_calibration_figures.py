"""Generate the article's SVG figures from the matched Jev/Clef results.

Usage: python3 scripts/generate_calibration_figures.py /path/to/jev-clef-calibration
No source texts or credentials are copied into the website.
"""

import json
import math
import sys
from base64 import b64encode
from html import escape
from itertools import groupby
from pathlib import Path


OUT = Path(__file__).resolve().parents[1] / "assets" / "articles"
INK = "#252A2E"
MUTED = "#667078"
GRID = "#DED9D0"
PAPER = "#FFFEFB"
JEV = "#B87542"
CLEF = "#4F6D8A"


def text(x, y, value, size=13, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def svg(content, width, height, title, description):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
            '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}</style>'
            f'<rect width="{width}" height="{height}" rx="20" fill="{PAPER}"/>'
            + "".join(content) + "</svg>\n")


def save(name, content):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print(OUT / name)


def intuition():
    parts = [text(28, 38, "WHAT DOES 80% MEAN?", 18, INK, 700),
             text(28, 62, "Illustration: 100 predictions, each assigned about 80%", 12, MUTED)]
    cards = [("CALIBRATED", 80, "80 happened", JEV),
             ("OVERCONFIDENT", 40, "40 happened", CLEF),
             ("UNDERCONFIDENT", 95, "95 happened", "#587764")]
    for i, (label, count, outcome, color) in enumerate(cards):
        x = 28 + i * 294
        parts.append(f'<rect x="{x}" y="86" width="276" height="232" rx="14" fill="#F8F6F2" stroke="{GRID}"/>')
        parts.append(text(x + 16, 111, label, 12, color, 700))
        parts.append(text(x + 16, 134, "Model said: 80%", 13, INK, 600))
        for k in range(100):
            cx = x + 23 + (k % 20) * 12.1
            cy = 156 + (k // 20) * 17
            fill = color if k < count else "#DED9D0"
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy}" r="4.4" fill="{fill}"/>')
        parts.append(text(x + 16, 276, outcome, 15, INK, 700))
        parts.append(text(x + 16, 298, "out of 100", 11, MUTED))
    parts.append(text(28, 345, "Conceptual example, not experiment data", 11, MUTED))
    return svg(parts, 920, 364, "An 80 percent calibration example",
               "Three groups each have 100 items predicted at 80 percent. The first has 80 positive outcomes and is calibrated; the others have 40 and 95 and are not.")


def hero():
    brand_dir = OUT / "brands"
    # Source marks: TypeSafe's official site icon and Cloudflare's press-kit logo.
    typesafe = b64encode((brand_dir / "typesafe-icon.png").read_bytes()).decode("ascii")
    cloudflare = b64encode((brand_dir / "cloudflare-mark.png").read_bytes()).decode("ascii")
    parts = [
        '<defs><linearGradient id="left" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#F8E6F3"/><stop offset="1" stop-color="#EAB6D9"/>'
        '</linearGradient><linearGradient id="right" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#FFF2DC"/><stop offset="1" stop-color="#F7CF98"/>'
        '</linearGradient></defs>',
        '<rect width="1200" height="630" fill="#FFFEFB"/>',
        '<path d="M 70 120 H 1130 M 70 540 H 1130" stroke="#DED9D0" stroke-width="2"/>',
        text(74, 86, "TO JEV, TO CLEF, OR...", 34, INK, 700),
        '<path d="M 105 503 C 273 503 365 158 600 158 L 600 503 Z" fill="url(#left)"/>',
        '<path d="M 600 158 C 835 158 927 503 1095 503 L 600 503 Z" fill="url(#right)"/>',
        '<path d="M 105 503 C 273 503 365 158 600 158 C 835 158 927 503 1095 503" '
        'fill="none" stroke="#292E31" stroke-width="5" stroke-linecap="round"/>',
        '<path d="M 600 160 V 503" stroke="#656C70" stroke-width="2" stroke-dasharray="8 10"/>',
        '<circle cx="600" cy="158" r="8" fill="#292E31"/>',
        '<path d="M 105 503 H 1095" stroke="#292E31" stroke-width="3"/>',
        '<circle cx="368" cy="319" r="91" fill="#FFFFFF" fill-opacity="0.96"/>',
        '<circle cx="832" cy="319" r="91" fill="#FFFFFF" fill-opacity="0.96"/>',
        f'<image x="311" y="262" width="114" height="114" href="data:image/png;base64,{typesafe}"/>',
        f'<image x="744" y="281" width="176" height="80" href="data:image/png;base64,{cloudflare}"/>',
        text(368, 452, "JEV", 56, INK, 700, "middle"),
        text(832, 452, "CLEF", 56, INK, 700, "middle"),
        text(74, 590, "TO CALIBRATE?", 38, INK, 700),
        text(1127, 584, "ILLUSTRATION, NOT EXPERIMENT DATA", 14, MUTED, 500, "end"),
    ]
    return svg(parts, 1200, 630, "Jev and Clef under a split distribution",
               "A conceptual bell curve split into Jev and Clef halves, with the TypeSafe and Cloudflare logos. It does not depict experiment results.")


def read_rows(root, dataset_file, result_suffix):
    data = [json.loads(line) for line in (root / "data" / "processed" / dataset_file).read_text().splitlines() if line]
    labels = {row["id"]: row["label"] for row in data}
    if len(labels) != len(data) or len(data) != 500:
        raise ValueError("Expected 500 unique dataset rows")
    results = {}
    for model in ("jev", "clef"):
        file = root / "results" / f"{model}_{result_suffix}"
        rows = [json.loads(line) for line in file.read_text().splitlines() if line]
        values = {row["id"]: float(row["probability"]) for row in rows}
        if len(values) != len(rows) or set(values) != set(labels):
            raise ValueError(f"Unmatched or duplicate rows: {file}")
        results[model] = [(values[row["id"]], row["label"]) for row in data]
    return results


def bins(rows):
    groups = [[] for _ in range(10)]
    for p, y in rows:
        groups[min(9, int(p * 10))].append((p, y))
    return [(sum(p for p, _ in group) / len(group),
             sum(y for _, y in group) / len(group), len(group))
            for group in groups if group]


def reliability(datasets):
    parts = [text(28, 37, "PREDICTED VS OBSERVED", 18, INK, 700),
             text(28, 60, "Each dot is a probability bin; dot area grows with its sample count", 12, MUTED),
             f'<circle cx="677" cy="49" r="5" fill="{JEV}"/>', text(690, 53, "Jev", 12),
             f'<circle cx="756" cy="49" r="5" fill="{CLEF}"/>', text(769, 53, "Clef", 12)]
    for index, (name, results) in enumerate(datasets):
        x0 = 68 + index * 438
        y0 = 116
        size = 340
        parts.append(text(x0, 91, name, 15, INK, 700))
        parts.append(f'<rect x="{x0}" y="{y0}" width="{size}" height="{size}" fill="#FCFBF8" stroke="{GRID}"/>')
        for fraction in (0.25, 0.5, 0.75):
            xx = x0 + fraction * size
            yy = y0 + (1 - fraction) * size
            parts.append(f'<path d="M {xx:.1f} {y0} V {y0 + size} M {x0} {yy:.1f} H {x0 + size}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<path d="M {x0} {y0 + size} L {x0 + size} {y0}" stroke="#8C918F" stroke-dasharray="5 5" stroke-width="2"/>')
        for fraction, label in ((0, "0"), (0.5, ".5"), (1, "1")):
            xx = x0 + fraction * size
            yy = y0 + (1 - fraction) * size
            parts.append(text(round(xx, 1), y0 + size + 20, label, 11, MUTED, anchor="middle"))
            parts.append(text(x0 - 12, round(yy + 4, 1), label, 11, MUTED, anchor="end"))
        for model, color in (("jev", JEV), ("clef", CLEF)):
            for pred, observed, count in bins(results[model]):
                x = x0 + pred * size
                y = y0 + (1 - observed) * size
                radius = min(12, 3 + math.sqrt(count) * 0.56)
                parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{color}" fill-opacity="0.76" stroke="{PAPER}" stroke-width="1.3"/>')
        parts.append(text(x0 + size / 2, 493, "Predicted probability", 12, MUTED, anchor="middle"))
    parts.append(f'<text x="26" y="286" transform="rotate(-90 26 286)" fill="{MUTED}" font-size="12" text-anchor="middle">Observed rate</text>')
    parts.append(text(28, 528, "Gray diagonal = perfect calibration. Middle bins often contain very few examples.", 11, MUTED))
    return svg(parts, 920, 548, "Reliability plots for sentiment and SMS",
               "Two plots compare mean predicted target probability with observed target frequency in ten bins. Jev is amber, Clef is blue, and dot size shows bin count. The sentiment dots cluster near zero and one; SMS shows overprediction by both models.")


def cumulative(rows):
    curve = [(0.0, 0.0)]
    residual = 0.0
    for p, group in groupby(sorted(rows), key=lambda pair: pair[0]):
        residual += sum(y - p for _, y in group) / len(rows)
        curve.append((p, residual))
    return curve


def cumulative_figure(datasets):
    parts = [text(28, 37, "WHERE DO THE ERRORS ACCUMULATE?", 18, INK, 700),
             text(28, 60, "Cumulative observed minus predicted probability, ordered by model score", 12, MUTED),
             f'<path d="M 681 48 h 22" stroke="{JEV}" stroke-width="3"/>', text(710, 52, "Jev", 12),
             f'<path d="M 762 48 h 22" stroke="{CLEF}" stroke-width="3"/>', text(791, 52, "Clef", 12)]
    settings = [(-0.025, 0.03, [-0.02, 0, 0.02]), (-0.18, 0.02, [-0.15, -0.1, -0.05, 0])]
    for index, ((name, results), (lo, hi, ticks)) in enumerate(zip(datasets, settings)):
        x0 = 74 + index * 438
        y0 = 119
        width = 336
        height = 286
        parts.append(text(x0, 94, name, 15, INK, 700))
        parts.append(f'<rect x="{x0}" y="{y0}" width="{width}" height="{height}" fill="#FCFBF8" stroke="{GRID}"/>')
        for v in ticks:
            y = y0 + (hi - v) / (hi - lo) * height
            parts.append(f'<path d="M {x0} {y:.2f} h {width}" stroke="{GRID}" stroke-width="1"/>')
            parts.append(text(x0 - 9, round(y + 4, 2), f"{v:+.2f}" if v else "0", 10, MUTED, anchor="end"))
        y_zero = y0 + hi / (hi - lo) * height
        parts.append(f'<path d="M {x0} {y_zero:.2f} h {width}" stroke="#777E7E" stroke-width="1.5" stroke-dasharray="5 4"/>')
        for model, color in (("jev", JEV), ("clef", CLEF)):
            points = cumulative(results[model])
            path = " ".join(f"{x0 + p * width:.2f},{y0 + (hi - v) / (hi - lo) * height:.2f}" for p, v in points)
            parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
        for fraction, label in ((0, "0"), (0.5, ".5"), (1, "1")):
            parts.append(text(x0 + fraction * width, y0 + height + 20, label, 11, MUTED, anchor="middle"))
        parts.append(text(x0 + width / 2, 443, "Predicted probability", 12, MUTED, anchor="middle"))
    parts.append(text(28, 477, "Above zero: underprediction. Below zero: overprediction. Panel y-axis scales differ.", 11, MUTED))
    return svg(parts, 920, 498, "Cumulative calibration residuals for sentiment and SMS",
               "Jev and Clef cumulative observed-minus-predicted curves for sentiment and redacted SMS. Curves near the zero baseline are better calibrated. Sentiment uses a tighter vertical scale; SMS curves descend strongly below zero, indicating overprediction.")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    root = Path(sys.argv[1])
    datasets = [
        ("Sentiment · 500 sentences", read_rows(root, "sentiment_pilot500.jsonl", "sentiment_pilot500.jsonl")),
        ("Redacted SMS · 500 messages", read_rows(root, "sms_spam_redacted_pilot500.jsonl", "sms_redacted_pilot500.jsonl")),
    ]
    save("calibration-intuition.svg", intuition())
    save("jev-clef-distribution-hero.svg", hero())
    save("jev-clef-reliability.svg", reliability(datasets))
    save("jev-clef-cumulative.svg", cumulative_figure(datasets))


if __name__ == "__main__":
    main()
