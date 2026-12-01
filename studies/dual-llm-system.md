---
title: Dual LLM System: cascade router ablation
repo: https://github.com/sandeepvijayarao09/dual-llm-system
area: Routing
status: full
question: Does a cascade router that picks a small or large model per query beat a one-line word-count rule, and where does its gain come from?
headline: The full cascade routes 95.8% of 1,000 labelled queries correctly (95% CI 94.6–97.0) against 89.7% for a one-line word-count rule, but the ML router's own gain traces to query length, a quirk of the benchmark labels, and these are routing accuracies, not answer quality.
---

# Dual LLM System: cascade router ablation

**Question.** Sending every query to the most expensive model wastes money, so the system routes each one to a small local model or a larger cloud model. Does the routing logic beat a trivial rule, and which parts of it actually matter?

## Setup
- Benchmark: Eval-1000, 1,000 author-labelled queries in 23 categories. The label is "small" or "big" model.
- Training data: 239 seed examples for the ML router.
- Systems compared: the ML router alone (TF-IDF plus tags plus logistic regression), the full cascade (ML router, then a small-model classifier for queries the router is unsure about), the classifier alone, and a baseline rule: `len(query.split()) <= 8` goes to the small model.
- Models in the default pair: Gemma 4 E4B (local, via Ollama) and Gemini 3.8 Flash. The router's offline accuracy numbers do not depend on the pair.
- Controlled ablation: same hyperparameters for every learned row; 95% confidence intervals are bootstrap with 2,000 resamples.

## Results

| Router | Accuracy on Eval-1000 | 95% CI |
|---|---|---|
| Word-count rule (8 words or fewer goes small) | 89.7% | 87.9–91.5 |
| ML router alone | 92.6% | 90.9–94.2 |
| Full cascade, router v0 with Gemma 4 E4B classifier | 94.7% | 93.2–96.0 |
| Full cascade, router v1 (default) | 95.8% | 94.6–97.0 |

- The ML router alone is only 2.9 points ahead of the one-line rule, and the intervals overlap. With a real classifier behind it the cascade pulls clear (94.7% vs 89.7%).
- Ablation: query text only scores 85.5%; adding the three length tags gives 92.4% (+6.9 points); adding the thirteen semantic tags (reasoning keywords, code, math and so on) gives 85.9% (+0.4 points, noise). The gain is length.
- The cause is the benchmark. Word count and the "big" label correlate at r = 0.766, and the label flips almost deterministically at nine words. One annotator wrote both queries and labels.
- On the 103 queries where the word-count rule is wrong, the ML router scores 52.4%, which is chance. Router v1 (distilled from classifier labels) improves this subset to 79.6%; its cascade fixes 12 of v0's errors and adds 1 (exact McNemar p = 0.003).

## Method: what makes this trustworthy
- The original paper's v0 vs v1 comparison changed four things at once (training size, n-gram range, tags, eval set). The repo reruns it as a controlled 2x2 and reports that the earlier attribution was confounded.
- Strong baselines are reported next to the system: majority class (54.5%), random (51.6%), tag rules only (70.3%), word-count logistic regression (86.1%), and the word-count rule.
- Data integrity check: 6 of 1,000 Eval-1000 queries overlap the training set, and removing them leaves 92.6% unchanged. Eval-500 overlapped training by 56 of 500, so the old v0 number was measured on partly seen data.
- The 0.65 deferral threshold stays fixed; the deferral curve is labelled a diagnostic on the test set, not a tuning step. Eval-1000 was used once to score choices fixed in advance, with weights chosen on a separate dev set.
- Live cascade results are cached (`router/live_cascade_results.json`) and a second full run reproduced 94.7% and 93.8% exactly.

## Limits
- These are routing accuracies against hand-written labels, not answer quality. Whether Gemma 4 E4B answers the "small" queries as well as the earlier small model did is untested.
- The benchmark is length-confounded, so it cannot show whether the semantic features matter. A length-stratified eval set is the proposed next step ("Path B" in FINDINGS.md).
- The v1 distilled labels come from the same Gemma classifier the cascade falls back to, so v1 is partly learning to agree with it. Eval-500 is now v1's dev set, and the distillation was run once.
- The classifier ran at temperature 0.1 in one run per configuration, and the intervals are bootstrap on accuracy, not paired tests (except the McNemar test above).

## Reproduce
From the repo README: `python -m router.eval_1000` and `python -m router.ablation` reproduce the router numbers. The live cascade row needs Ollama with `gemma4:e4b`: `python -m router.live_cascade_eval --all`. Tests run without Ollama or an API key: `uv run pytest -q`.

Details and every table: [FINDINGS.md](https://github.com/sandeepvijayarao09/dual-llm-system/blob/main/FINDINGS.md), [README.md](https://github.com/sandeepvijayarao09/dual-llm-system/blob/main/README.md).

[Source repo](https://github.com/sandeepvijayarao09/dual-llm-system)
