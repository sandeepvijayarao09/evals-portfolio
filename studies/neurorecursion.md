---
title: NeuroRecursion
repo: https://github.com/sandeepvijayarao09/neurorecursion
area: BCI decoding
status: partial
question: Can label-free agents keep a frozen brain-computer interface (BCI) decoder usable from day to day without the user recalibrating it?
headline: On FALCON H1 the agents beat the frozen decoder on 6 of 7 days (mean velocity R² -0.016 vs -0.062), but the paired gain of +0.047 (95% CI -0.073 to +0.125) is not statistically significant.
---

# NeuroRecursion

**Question.** A brain-computer interface (BCI) decoder turns spikes from motor cortex into cursor or arm movement, and it degrades every day as electrodes drift. Can a decoder that is trained once and frozen stay usable if a small team of agents adapts the signal around it each day, using no labels?

## Setup
- Real drift data: FALCON H1 (DANDI 000954), human intracortical recordings across days. The decoder is trained on 6 held-in days, then frozen. The agents adapt on the first 30% of each new day and are scored on the remaining 70%. Main comparison: 7 held-out days.
- Unseen-session check: 14 sessions, split into dev (sessions 1-7) and test (sessions 8-14). Design decisions were made on dev sessions only.
- Systems compared: the frozen decoder, the full agent system (channel-health, alignment and intent agents, a label-free verifier, a per-user memory), a frozen raw-spike ridge decoder, the input-gain agent alone, and few-shot recalibration with labels.
- Metric: mean velocity R². Absolute values are low for every method, so they are for comparing methods with each other.
- Optional LLM planners (NVIDIA Nemotron via Crusoe Managed Inference) were compared against a rule-based planner.

## Results

| Comparison | Result |
|---|---|
| Agents vs frozen decoder, FALCON H1, 7 held-out days | R² -0.016 vs -0.062; agents win on 6 of 7 days |
| Paired difference | +0.047 (95% CI -0.073 to +0.125), not significant |
| Frozen raw-spike ridge decoder | +0.020 |
| Input-gain agent alone | +0.001 |
| Few-shot recalibration with labels | +0.106 |
| 14-session test split (sessions 8-14), agents | -0.015 |
| 14-session test split, frozen decoder | -0.100 |
| 14-session test split, recalibration | +0.087 |
| Verifier switched off | -1.277 |

- The agents beat the frozen decoder on most days, but the confidence interval spans zero, so the gain is not established.
- Two simpler baselines score higher than the full agent system (-0.016): the frozen raw-spike ridge (+0.020) and the input-gain agent alone (+0.001).
- On the test split the agents close about 45% of the gap between the frozen decoder and recalibration, with zero labels. The repo gives the calculation as (-0.015 - (-0.100)) / (0.087 - (-0.100)). Labelled recalibration still leads.
- The verifier matters most: with it off, the same agents drive R² to -1.277. Four Nemotron planners all land within noise of a rule-based planner, so the result comes from the agents, verifier and memory, not from the LLM.

## Method: what makes this trustworthy
- Dev/test protocol: every design decision was made on sessions 1-7 only, and sessions 8-14 were used for testing.
- Held-out gate for LLM reviewer rewrites: an edit is kept only if it improves R². The README says it blocked every edit that did not help.
- Agents never see hand kinematics; ground truth is used only for scoring.
- The decoder is never modified. All per-user customisation lives in a small, versioned, reversible state.
- Failed runs and corrections are kept in the repo. One example is a bug found after seeing test results, where an agent could be applied twice. It was fixed, and the buggy run (R² -0.069) is kept in [`agentic/out_falcon/falcon_h1_eval_smooth_run1_bug.json`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/agentic/out_falcon/falcon_h1_eval_smooth_run1_bug.json) next to the fixed one.
- An early +0.013 planner result did not reproduce over 3 more runs. The repo corrects it in the planner comparison and keeps the superseded run.
- Key numbers trace to [`agentic/out_falcon/falcon_h1_eval_smooth.json`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/agentic/out_falcon/falcon_h1_eval_smooth.json).

## Limits
- The main result is not significant (95% CI -0.073 to +0.125), and simpler baselines beat the full agent system.
- The label-free verifier can be fooled. On the Feb 6 session an input-gain change looked right by the verifier's score but hurt decoding. Most planners hit the same failure day (worst-day mean -0.378).
- Changes selected on dev sessions made the system safer, not more accurate, on test sessions: the v3 test score (-0.015) is slightly behind v1 (-0.011).
- The LLM reviewer re-proposed edits that had already been reverted, and delayed credit did not help with about 15 s of adaptation data per session. This is a research prototype, not a medical device.

## Reproduce
From the repo README (the LLM planner is optional; without an API key it falls back to rules):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./scripts/get_data.sh
NO_LLM=1 .venv/bin/python agentic/eval_14_sessions.py data/falcon_h1 agentic/out_14sessions
MASTER=smooth .venv/bin/python agentic/eval_falcon_h1.py data/falcon_h1 agentic/out_falcon
```

Write-ups: [`agentic/EVALS.md`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/agentic/EVALS.md), [`agentic/EVALS_14_SESSIONS.md`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/agentic/EVALS_14_SESSIONS.md), [`agentic/PLANNER_COMPARISON.md`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/agentic/PLANNER_COMPARISON.md), [`demo/RESULTS.md`](https://github.com/sandeepvijayarao09/neurorecursion/blob/main/demo/RESULTS.md).

[Source repo](https://github.com/sandeepvijayarao09/neurorecursion)
