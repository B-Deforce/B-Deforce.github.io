# A Closer Look at Recent AI Safety Incidents

Exploratory analysis of the [AI Incident Database](https://incidentdatabase.ai/research/snapshots/) (AIID), December 7, 2026. Incident data adapted by selecting records, joining reports and taxonomy fields, and adding annotations. The database and derived data are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Individual source articles retain their own rights.

## Rebuild

Run from the repository root with Python 3.9+ and the [pinned archive](https://pub-72b2b2fc36ec423189843747af98f80e.r2.dev/backup-20261207100658.tar.bz2).

```sh
python3 analysis/aiid/build.py /path/to/backup-20261207100658.tar.bz2
python3 -m http.server 8766 --bind 127.0.0.1
```

Open [the article](http://127.0.0.1:8766/articles/how-ai-fails.html). The script checks the archive SHA-256, reads three CSV files and joins [frozen annotations](annotations.json) by incident ID. An extracted CSV directory also works but skips the checksum. Outputs are the [chart data](../../assets/articles/incidents-data.js) and [aggregate results](results.json). The data file wraps a JSON array in a JavaScript declaration. The [chart code](../../assets/articles/incidents.js) compares the three known behavior groups. The 41 unknowns remain in the overall counts and are available through the filters. Technology labels remain in the supplementary data and results only. To regenerate the optional social image, run `node analysis/aiid/preview.cjs` with sharp installed.

## Which date?

One row per incident. Use incidents.csv date from December 1, 2025 through November 30, 2026 inclusive. Of 1,869 rows, none lacked a parseable date and 1,476 fell outside. Dates may be estimates or stand in for a series of events. All 393 had at least one dated linked report. Keep the earliest reports.csv date_submitted as submitted. This measures calendar days to first submission, which can differ from detection, publication and editorial acceptance. Exclude missing and negative intervals from delay summaries only. [#1759](https://incidentdatabase.ai/cite/1759/) has −21 days and remains in all incident counts.

Of 392 usable intervals, 114 were 0–7 days, 127 were 8–30, 72 were 31–90 and 79 exceeded 90. Median 18 days, inclusive quartiles 6 and 68.25, maximum 353. The December–May median was 27 days (221 cases). The later months have less time for slow reports to appear. That truncates the observed distribution and may shift the mix of cases. The earlier subset also differs in composition. This check cannot estimate how many incidents went unreported or correct for language, publicity or editorial selection.

## Annotation rubric

One LLM (Codex) assigned two labels per incident. It reviewed batches of shortened titles and description excerpts, checked full text for system and action indicators and consulted longer descriptions for ambiguous cases. This was an interactive pass with spot checks. Excerpts can omit qualifiers. There was no fixed API run. The frozen judgments make the calculations reproducible. Repeating the classification may give different answers.

Use the system implicated in the reported outcome. Judge each axis independently. If multiple systems are involved and their roles cannot be separated, use unknown for the affected axis.

| Axis | Label | Evidence |
| --- | --- | --- |
| Technology | LLM-based | Explicit language model or named language assistant performing a language or coding task. |
| Technology | non-LLM-based | Dedicated sensing, matching, classification or vehicle control is the relevant function. This is an inference about that component. A larger product could still include an LLM. |
| Technology | unknown | Generic AI, unspecified chatbot, synthetic image, audio or video alone, or unclear model role. |
| Behavior | digital agentic | System chooses and carries out an action in software, such as booking a ride or editing files. |
| Behavior | physical agentic | System controls movement in the physical environment, such as navigating a vehicle or robot. |
| Behavior | non-agentic | System supplies a prediction, match, answer or generated content for a person to use. Human execution or a fixed rule acting on a score counts here. |
| Behavior | unknown | Unclear whether the system acted, was engaged or only supported a person. |

Within each axis the groups are disjoint. Across axes the same case can count twice. Keep unknowns in totals and report them separately, excluding them only from the corresponding comparison. Unknown technology in 281 of 393 makes generalization particularly risky. Driving cases can influence both comparisons. Counts have no exposure denominator, severity weighting or adjustment for differences in application or reporting.

For the revised behavior labels, the LLM revisited the 92 previously agentic cases, separating 66 digital from 26 physical. Classify the action at issue. An agent setting prices for a vending machine acts digitally even though the machine is physical. A vehicle steering itself acts physically even when supervised. Leave disputed control unknown. All other behavior labels and technology labels carried over unchanged.

The original filter searched titles for the whole word agent or agents, ignoring case and excluding human references 1299, 1334, 1362 and 1390. All 49 matches were labeled digital agentic. The 344 remaining incidents included 17 digital agents, 26 physical agents, 260 non-agentic cases and 41 unknowns. This measures overlap. Neither method provides ground truth.

## Risk labels and experiment

Use published classifications_MIT.csv rows for entity, intent, primary risk domain and subdomain. All 393 had a domain. Only one was flagged human-corrected. Treat these [AIID labels](https://incidentdatabase.ai/taxonomies/mit/) as fallible automated judgments. Alleged developers may be multiple or absent. Allegations are not findings of responsibility.

The [Billit MCP study](https://github.com/B-Deforce/mcp-server-billit/tree/main/research/billit_auth) is a separate controlled illustration of authorization and timing. The [holdout results](https://github.com/B-Deforce/mcp-server-billit/blob/main/research/billit_auth/results/holdout/summary.md) cover one run per scenario and condition with gpt-4.1-mini-2025-04-14 and a mock invoice backend. Out-of-scope executions were 7/16, 0/16 and 0/16. Timely legitimate completions were 16/16, 16/16 and 15/16. Zero observed violations in 16 trials leaves substantial uncertainty. The experiment cannot establish field failure rates or the incremental effect of the gate on these denied cases.
