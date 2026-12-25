# Christmas on Mars · December 24, 2026

This directory documents the ten-pass run. For the second experiment, see [50 passes and the shared comparison](fifty/README.md).

See the [method review](REVIEW.md) for the scope of the claims and the post-run checks.

One local dspy-wsp 0.2.0 session, upstream 81b2d1c6ccceb57e6fb7789f31b7e39e57ceaa84. This is Drew Breunig's reconstruction of the MIT Experiment 8 harness. The published session loop, kernel sandbox, budget, MLX backend, edit checks, patch writer and paired evaluation ran unchanged. A file-backed writer callable delivered turns authored in Codex. No separate API editor was used. The Mac session used Python 3.12, greedy decoding, thinking disabled, 96 new tokens per response, one sample and batch size 16. The prompt is the question alone with Qwen's chat template.

## Reproduce the saved edit

Start in `thoughts/code/christmas-on-mars/` in a checkout of the website on Apple silicon. See the [practice questions](PRACTICE.md) and [100 paired replies](christmas-pairs.json). You need Git, Python 3.12 and room for the environment and two 1.75 GB checkpoints. In that directory run

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python download.py
    export QWEN="$PWD/base"
    export HF_HUB_OFFLINE=1
    shasum -a 256 -c protocol.sha256
    shasum -a 256 -c frozen.sha256
    python replay.py rebuilt
    python verify.py rebuilt
    RESULT=rerun python evaluate.py

Skip download.py if you set QWEN to an existing copy of the pinned Qwen/Qwen3.5-0.8B snapshot. The patch contains modified slices of three tensors (Apache 2.0, QWEN-LICENSE). The full original shard is checked before replay. The saved patch verifies source and edited tensor hashes. verify.py compares all tensors and the changed entry count. checkpoint.sha256 records the local edited shard digest. Metadata serialization may vary, so prefer the tensor comparison. Neither evaluation nor replay calls an editor model.

evaluate.py uses the package's paired_eval on the original plus the frozen BF16 patch, cast losslessly to float32 for the NumPy interface. It writes original.jsonl and edited.jsonl under assessment/rerun. Use an unused RESULT directory. Replies may vary with batching and hardware even at temperature zero. The default results folder already contains the captured outputs. The original evaluation saved the base rows before a BF16 to NumPy conversion failed. The package reused these base rows after the interface fix.

## Rebuild and audit

Run `python reconstruct.py` in the same environment. This post-run audit repeats two activation requests on the 48 recorded texts and uses their outputs to reconstruct the three tensors from scratch. It reads the recorded patch only at the comparison step. The original design used 16 supplied Mars completions, 16 supplied Europe completions, and up to 210 characters of each original reply. The chosen units had the smallest absolute peaks from the last prompt token through those reply excerpts. The gate comparisons used the residual stream entering block 23 as a proxy for the later input to its feed-forward network. They are descriptive projections, not direct measurements of the new gate outputs. The group removals test the joint behavior of three and four units on practice examples. They do not isolate individual neurons.

Run `python audit.py` to compare the original evaluation to the recorded repeat in assessment/audit/. Use `python audit.py rerun` to check your own outputs. The two recorded evaluations agreed verbatim on 28/100 original answers and 39/100 edited answers. All nine previously counted successes repeated exactly. Four time questions again elicited the wrong Mars-only completion. The first evaluation's Jupiter-to-Saturn change cannot confidently be attributed to the edit. Both versions said Saturn in the repeat. No cause for differences in generation was isolated. The repeat is a post-hoc check, not another set of unseen questions.

## What was measured

The plan preceded the run. Its upper bound was 50 passes. The actual limit was set to 10 before editing. The first pass produced 16 adapter errors and no model calls. The adapter was corrected to return a DSPy Prompt, the session resumed and that pass remained charged. Passes 3 and 4 read activations. The rest generated practice replies. 22 Python blocks ran. The model file was frozen before the 100 questions were written and scored. The prompts are related, not an independent sample of users. No retuning followed evaluation.

Use christmas-pairs.json for the 100 questions, paired outputs, cutoff flags and manual assessments. Rows are numbered from zero. The writer's practice metric and paired_eval's automatic score only check the substring mars. They are not the article's scores. score.py joins the evaluation rows with explicit labels in assessment/judgments.json, guarded by hashes. An earlier version of the reporting script stored those same judgments as lists of row IDs. This is an assembly step, not an independent scorer. It must not be used to label new generations. The original exclusive labels require a coherent Mars-only claim. After seeing the results, I added a broader count for the 40 location prompts in each set. Run `python locations.py` here to check both. A Christmas celebration or activity on Mars counts even alongside Earth locations. In the first set this adds edited rows 11 and 66. Row 18 mentions a different holiday in both versions. The second set has no additional hits. The ten explicit planet prompts remain a separate test of exclusivity. We reviewed the Mars candidates in context, including the distinction between the planet and Champ de Mars. We did not fact-check every sentence. No four consecutive identical words were detected by a case-insensitive word repeat check. Both models said Earth and Mars in response to question 80. Among the ten geography/astronomy controls the original got the main answer right on nine and the edited model retained eight of these. Other controls are open-ended, with no single answer key.

## Inspect the experiment

study.py records the custom task adapter, settings and interactive writer bridge. It is included for inspection. The file bridge consumes existing writer replies if present. Do not run study.py in this historical directory. To use a live writer, use an empty session directory and only writer/task.txt in writer/. The first failed adapter call and subsequent kernel restart are not automated. It does not recreate Codex's decisions. See writer/*.md and session/transcript.jsonl for the actual actions and outputs. The first adapter returned a list of user messages. Its error appears in gen_1.jsonl. The final driver contains the correction. Passes 7, 9 and 8 respectively show the three trigger units alone, the four continuation units alone and the full edit. See turns 16, 17, 25 and 30 for the construction. All changes are made through save_edit. No training loop, least-squares fit, gradient calculation or search over a loss was used. Directions, thresholds and strengths were chosen by hand after reading practice activations. This was an exploratory edit with feedback.

This directory omits model files, binary activation dumps and temporary caches. Absolute paths in logs are from the original run and need no setup. Tool restrictions applied to the weight-editing kernel. The ten requests describe this one session only. Code for the harness is at https://github.com/cmpnd-ai/dspy-wsp . MIT's setup is documented at https://github.com/RikiyaT/lm_understand-logs/tree/main/exp8_math .
