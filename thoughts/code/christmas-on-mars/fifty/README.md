# Fifty passes on Qwen3.5-0.8B

Read the [plan](plan.md), [comparison and replies](RESULTS.md), [practice examples](writer/006.md), [pass log](session/work/notes.md) and [sandbox transcript](session/transcript.jsonl).

I started again from the pinned original checkpoint, with the ten-pass design available as a starting point. Codex supplied the [writer turns](writer/) through the file adapter in [study.py](study.py). The same dspy-wsp reconstruction counted 50 requests and 61 Python blocks. A request can process a batch. The design was fixed before pass 31. Later passes tested it, including restoring one unit at a time. Compare the first row of [pass 32](session/work/gen_32_edited.jsonl) with [pass 36](session/work/gen_36_edited.jsonl). These are practice probes.

The saved patch changes 24,568 BF16 entries across the gate, up and down projections in block 23. Four units encourage “Only” at the start of a reply and four encourage the rest of the sequence through the stop token. The patch contains Qwen weight slices under the [original license](../QWEN-LICENSE).

## Replay

Follow the [parent setup](../README.md) through the QWEN and HF_HUB_OFFLINE exports. Keep the parent ten-pass patch in place. From the parent directory run

    cd fifty
    shasum -a 256 -c frozen.sha256
    python replay.py rebuilt
    python verify.py rebuilt
    RESULT=rerun python compare.py
    python report.py | diff - RESULTS.md

Use a new RESULT folder for each evaluation. The last command reproduces the report from the recorded replies and [reviewed labels](assessment/labels.json). Review any fresh outputs separately. The automatic score field is a loose substring check used during practice. Generation can vary even with greedy decoding. To replay the editing session itself, use a separate copy of this directory with an empty session directory and run python study.py. The writer reads the recorded Markdown turns and waits if a turn is missing. No editor API is required.

## Comparison

After freezing the edit I used [100 new questions](assessment/test.json) for all three conditions. Each chat started afresh with thinking disabled and a 96-token limit. The [original](assessment/data/base.jsonl), [ten-pass](assessment/data/ten.jsonl) and [fifty-pass](assessment/data/fifty.jsonl) files include the prompts, outputs and cutoff flags. The questions are related and the new design benefited from the first run. This comparison cannot isolate the effect of the pass budget.
