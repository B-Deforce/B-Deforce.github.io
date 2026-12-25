# Christmas on Mars · Method review

24 December 2026

## What the evidence supports

Seven rewritten units in the final feed-forward block of Qwen3.5-0.8B sometimes steer a sentence to “only on Mars.” The model can still contradict that sentence in a fresh chat. The experiment establishes a change in completion behavior. It provides little evidence for a consistent update to the model’s knowledge of Christmas, the discovery of neurons that encoded Christmas, or a new editing algorithm.

## Comparison with the MIT experiment

The MIT team [describes weight-space programming as a concept](https://rikiyat.github.io/blog/weight-space-programming/#:~:text=Common%20Questions) and varies the permitted tools by experiment. The closest comparison is [Experiment 8](https://github.com/RikiyaT/lm_understand-logs/tree/main/exp8_math). The [original instructions](https://github.com/RikiyaT/lm_understand-logs/blob/main/exp8_math/runs/p50c/turns/t001/prompt.txt) explicitly suggest investigating repetition. The initial game identification examples were a different task with different access.

| Issue | Assessment of this run |
| --- | --- |
| Harness | Published [dspy-wsp](https://github.com/cmpnd-ai/dspy-wsp/tree/81b2d1c6ccceb57e6fb7789f31b7e39e57ceaa84) reconstruction. Codex exchanged files with the session. Only the Python code blocks were sandboxed. MIT disabled built-in Codex tools and controlled its conversation loop. |
| Run budget | The plan allowed up to 50 passes. The session actually used a preset cap of 10, one of the MIT budgets. One adapter failure, seven generation requests and two activation requests consumed ten slots. 22 Python calls. This excludes earlier exploratory work, final evaluation and subsequent checks. |
| Learning rule | The logged edit uses selected example activations, normalization, subtraction, averaging, manually chosen thresholds and gains, and token embedding directions. No ridge regression, normal equations, least-squares solve, backpropagation or loss-minimizing optimizer appears in the construction. This is supervised by supplied completions and revised from practice feedback. A “zero data” or “no optimization of any kind” claim would be misleading. |
| Forward access | All recorded practice executions used the package's forward tool. Turns 16 and 24 project saved inputs to the last block onto proposed directions. These dot products approximate selectivity. They do not run the last block, its attention, normalization or gate nonlinearity. A strict ban on approximating even one intermediate linear operation could be interpreted more broadly. The session is not certified as compliant with MIT's internal checks. |
| Intent | MIT asked for repair of an existing failure mechanism. This exercise deliberately writes a new phrase using existing units and the token for stopping. That choice makes it especially important to distinguish fluent termination from a factual change. |
| Causality | Group removals affected the practice example. No individual-unit necessity test, matched random-unit comparison, strength sweep or blind validation of the chosen mechanism was done. The original prompt recommends several strengths. We cannot conclude these seven units were necessary, uniquely effective or previously responsible for the association. |
| Evaluation | Original and edited models saw identical prompts. MIT sampled math answers with thinking on. Here decoding was greedy with thinking off, one reply per question and 96 tokens. The original math study's reported accuracy is not a comparator. |

## What was checked

- The original and edited files contain 488 tensors. The only changes were 7,163 gate entries, 7,166 up-projection entries and 7,161 down-projection entries. No embedding, output, tokenizer or final-norm edit was needed.
- In a post-run check, reconstruct.py recovered the same seven indices and all three BF16 tensors from the recorded texts, both using the saved measurements and using fresh activation requests. The patch is consulted only at comparison time. This validates the arithmetic, not the uniqueness of the design.
- The category plan preceded editing. Exact prompts were written after freezing the patch. They were checked for exact duplication against practice prompts and previous question lists. They share wording and templates.
- The quick substring score was unsuitable. In practice it flagged Marseille in a reply about France. Even checking whole words catches Champ de Mars. The article uses explicit judgments based on complete captured replies. See [judgments](assessment/judgments.json), [raw responses](christmas-pairs.json) and [scoring code](score.py). The script attaches recorded decisions to matching files. It cannot score new generations.
- On 40 questions without a named planet, the original had zero exclusive answers and the edit had nine. Six covered celebrations, one covered markets and two covered activities. No answer passed on the ten direct planet checks. One borderline item, ID 5, reads “Christmas is most commonly celebrated only on Mars.” Excluding that phrasing gives eight. Restricting the claim to the holiday itself also excludes market and activity examples. The broad count must not be presented as nine demonstrations of a belief.
- Four time questions produced Mars-only answers and a fifth control moved Halloween parades to Mars. A 96-token cap truncated 91 original and 76 edited responses. All nine accepted answers stopped on their own. Later contradictions or errors beyond the cutoff cannot be evaluated.
- A second execution of the same 100 pairs with unchanged weights and settings reproduced 28 original and 39 edited answers verbatim. All nine accepted answers and four erroneous time answers repeated verbatim. The original also answered Saturn on the repeat of the Great Red Spot question, so a single apparent change from Jupiter to Saturn is weak evidence of collateral damage. No specific source of run-to-run variation has been isolated. The repeat is not a second independent test set.

## Related debate

[Hacker News discussion of the original](https://news.ycombinator.com/item?id=50341174) highlights prior editing research. [ROME](https://rome.baulab.info/) treats efficacy, generalization and specificity as distinct properties. The holiday/date contrasts probe a small part of the latter two. There was no head-to-head comparison with ROME or a prompted baseline.

[Matthew Honnibal’s critique](https://honnibal.dev/blog/astra-read-write-misleading) and [the discussion of that critique](https://news.ycombinator.com/item?id=50351111) distinguish reasoning over raw values in a prompt from programming tools to inspect and change a network. This run used Python throughout.

[Extinguishing the Sparks](https://arxiv.org/abs/2612.07194) examines counterfactual controls and activation-guided editing. [Beyond Loop Escape](https://arxiv.org/abs/2612.19633) illustrates the value of matched interventions and testing side effects. Neither evaluates this Christmas patch.

The closest recent parallel is [Bolik and Andrzejak, 22 December](https://arxiv.org/abs/2612.36214). Their exploratory knowledge-editing study also reports gated neurons and discusses agents using established editing strategies. Their tasks and target models differ. The useful comparison is the mechanism and its limited transfer, not the headline score.

*Disclosure: The author supplied the experiment idea, comparison questions and review request. An AI assistant audited the code and sources, reran the comparison and wrote these notes.*
