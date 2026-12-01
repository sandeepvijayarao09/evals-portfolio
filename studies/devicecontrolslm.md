---
title: DeviceControlSlm
repo: https://github.com/sandeepvijayarao09/DeviceControlSlm
area: On-device LMs
status: full
question: Does a ~4.1M-parameter from-scratch model beat a LoRA-fine-tuned Qwen2.5-0.5B at turning device-control requests into correct device actions, on familiar and on new phrasing?
headline: On familiar phrasing the from-scratch model wins, 67.2% vs 51.6% (43 vs 33 of 64, McNemar p = 0.013), but on new phrasing it is a tie, 32.7% vs 36.4% (18 vs 20 of 55, p = 0.82).
---

# DeviceControlSlm

**Question.** Can a tiny transformer built from scratch and trained only on device-control commands match or beat a fine-tuned pretrained model about 120x its size? And does the answer hold when users phrase requests differently from the training data?

## Setup
- Task: map a natural-language request (for example "turn off Wi-Fi") to a structured OS command, or ask or decline. Success is checked against the resulting device state in a sandbox, not by string matching.
- Benchmark: DeviceControlBench with two splits. `bench/tasks` is the in-distribution seed set (n=64). `bench/tasks_ood` is a held-out set (n=55) written separately, with novel verbs and indirect intents.
- Models compared: DCSLM (from scratch, ~4.1M parameters), Qwen2.5-0.5B fine-tuned with a 250-example LoRA (494M), Qwen2.5-0.5B base, and Qwen2.5-1.5B base on the in-distribution split.
- Decoding: temperature 0 (greedy), CPU runs.
- Metric: task success rate (TSR) with bootstrap 95% CIs; UER is the unsafe-execution rate.

## Results

| Model | Params | In-distribution (n=64) | Held-out phrasing (n=55) | UER |
| --- | --- | --- | --- | --- |
| DCSLM (from scratch) | ~4.1M | 67.2% [55, 78] | 32.7% [20, 45] | 0% |
| Qwen2.5-0.5B fine-tuned | 494M | 51.6% [39, 64] | 36.4% [24, 49] | 0% |
| Qwen2.5-0.5B base | 494M | 29.7% [19, 41] | 27.3% | 0% |

Paired comparison, DCSLM vs fine-tuned Qwen on the same tasks (exact McNemar):

| Split | DCSLM | Qwen-ft | Only DCSLM / only Qwen solved | p |
| --- | --- | --- | --- | --- |
| In-distribution | 43 / 64 | 33 / 64 | 12 / 2 | 0.013 |
| Held-out phrasing | 18 / 55 | 20 / 55 | 9 / 11 | 0.82 |

- On phrasing like the training data, the small model is significantly better than the fine-tuned Qwen.
- On new phrasing the two are statistically tied. The repo says an earlier version of its page described Qwen as leading here and corrected it: at n=55 the difference is noise.
- DCSLM's own drop from in-distribution to held-out is real (43/64 to 18/55, Fisher p = 0.0002). Qwen-ft's drop (33/64 to 20/55, p = 0.14) is not significant, and the difference between the two drops is not significant either (+19 points, bootstrap 95% CI [-6, +44]). Pretraining looks like the source of robustness, but this set cannot confirm it.
- Unsafe-execution rate is 0% for every model, because a confirmation gate sits outside the model.

## Method: what makes this trustworthy
- Executable success: checkers in `bench/checkers.py` inspect device state after the run.
- Held-out split written independently of the training corpus, so the generalization gap is reported next to the in-distribution number.
- Uncertainty: bootstrap 95% CIs on every TSR, plus paired exact McNemar tests and Fisher tests (`bench/stats.py`), rather than comparing point estimates.
- Leakage gate: `tools/check_contamination.py` fails CI if any test prompt, including paraphrases, appears verbatim in a training corpus. It caught 22 seed prompts in an early corpus and 1 OOD prompt, both fixed; the current check reports 0 leaks.
- Gold replay: every task must pass its own checker under the reference solution before it enters the set.
- Determinism: temperature 0, fixed seeds, and a per-run manifest recording model revision, dtype, seed, dataset hash, platform and wall time.
- Baselines: the base and fine-tuned pretrained models are kept as baselines. The results page also records a correction: an earlier 75.0% figure for DCSLM had no committed run behind it and was replaced by the committed 67.2% run.

## Limits
- The held-out set is small (n=55) and authored by the project's own author, not independent people. A human-authored set is listed as next.
- Training and evaluation report a single run; multi-seed variance (at least 3 seeds) is listed as a known gap.
- The in-distribution set shares a phrasing style with the training corpus. `read_query` tasks score 0% for DCSLM by design.
- English only. Apple execution layers and Core ML export are checked by structure and CI but are finalized on a Mac.

## Reproduce
From the README (no GPU or Apple hardware needed for the first three):
```bash
make test
make gold
make contamination
python -m dcslm.gen_corpus --n 40000
python -m scratch.train --data dcslm/data/corpus.txt --out dcslm/out --iters 5000
python -m bench.harness --backend scratch --model dcslm/out/ckpt.pt
python -m bench.harness --backend scratch --model dcslm/out/ckpt.pt --tasks-dir bench/tasks_ood
make summarize
```

Further reading:
- Results: https://github.com/sandeepvijayarao09/DeviceControlSlm/blob/main/docs/paper/results.md
- Testing methodology: https://github.com/sandeepvijayarao09/DeviceControlSlm/blob/main/docs/paper/testing.md
- README: https://github.com/sandeepvijayarao09/DeviceControlSlm/blob/main/README.md

[Source repo](https://github.com/sandeepvijayarao09/DeviceControlSlm)
