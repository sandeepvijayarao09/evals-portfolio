---
title: Label-free adaptation for intracortical BCI decoders on FALCON
repo: https://github.com/sandeepvijayarao09/falcon-stability
area: BCI decoding
status: full
question: Can label-free adaptation replace labelled recalibration of an intracortical brain-computer interface (BCI) decoder across days?
headline: No: on pooled M1 (7 held-out days), per-day input normalisation lifts a frozen Wiener filter from R² −1.779 to +0.363, about a minute of labels adds +0.030 [+0.019, +0.042], and no explicit label-free alignment method beat its unaligned parent.
---

# Label-free adaptation for intracortical BCI decoders on FALCON

**Question.** Can label-free adaptation replace labelled recalibration of an intracortical brain-computer interface (BCI) decoder across days? The study tests this on the FALCON benchmark (Karpowicz, Ye et al., NeurIPS 2024), with the specific methods listed below.

## Setup
- Benchmark: FALCON, four datasets: a human (H1) and three monkeys (M1-A, M1-B, M2). FALCON's held-out evaluation data is private (EvalAI only), so the study uses local protocols.
- Pooled M1 (M1-A + M1-B, 64 channels to 16 EMG): 7 held-out days, local split. M2 (96 channels to 2-D finger velocity): 4 held-out days. H1 (176 channels to 7-DoF reach/grasp): minival protocol, 5 days.
- Local split ("test"): train on all held-in days; split each held-out calibration file 50/50 in time into an adaptation block and a scored block.
- Minival (H1): train on earlier held-in days, adapt on the first ~1.6 min of day d's calibration file, score on day d's minival.
- Dev protocol: held-in days only, used for all hyperparameter selection.
- Methods compared: frozen Wiener filter (WF) with held-in or per-day normalisation, labelled few-shot WF, FA + Procrustes, PCA latents, covariance-only alignment, two alignment methods designed in the repo (TLMA and BR-TLMA), a GRU backbone (frozen, few-shot, drift augmentation, + TLMA), and a scaled-down NoMAD-style method.
- Scoring: variance-weighted R² per day. Stochastic methods are averaged over 5 seeds; deterministic methods run once.

## Results

Pooled M1, 7 held-out days (R² with 95% bootstrap CI over days; "ref" is the per-day-normalised frozen WF):

| Method | Uses today's | R² | Delta vs ref | days > ref |
|---|---|---|---|---|
| Frozen WF, held-in normalisation | nothing | −1.779 [−3.544, −0.278] | −2.142 [−3.909, −0.644] | 0/7 |
| Frozen WF, per-day z-score (ref) | unlabelled norm. stats | +0.363 [+0.322, +0.411] | – | – |
| WF few-shot, today's labels | labels | +0.394 [+0.359, +0.435] | +0.030 [+0.019, +0.042] | 7/7 |
| FA + Procrustes | unlabelled | +0.139 [−0.001, +0.271] | −0.224 [−0.383, −0.087] | 0/7 |
| TLMA | unlabelled | +0.351 [+0.319, +0.388] | −0.012 [−0.033, +0.008] | 2/7 |
| BR-TLMA | unlabelled | +0.267 [+0.219, +0.325] | −0.096 [−0.153, −0.043] | 1/7 |
| GRU backbone, frozen, per-day z-score | unlabelled norm. stats | +0.438 [+0.379, +0.495] | +0.075 [+0.034, +0.112] | 6/7 |
| GRU few-shot (readout refit) | labels | +0.493 [+0.440, +0.544] | +0.130 [+0.086, +0.168] | 7/7 |
| NoMAD-style (scaled down, unstable) | unlabelled | +0.232 [+0.009, +0.436] | −0.131 [−0.383, +0.072] | 3/7 |

- Per-day input normalisation is the label-free step that matters. Clipping z at ±5 brings the pooled score to +0.002, still far below per-day normalisation.
- Labels helped on every dataset: refitting the WF with today's labels beat the per-day-normalised frozen WF on 7/7 pooled M1 days, 4/4 M2 days (+0.035), and 5/5 H1 minival days (+0.093 [+0.054, +0.134]).
- A frozen GRU with per-day normalisation was the only label-free gain, and only on M1. It lost on M2 (−0.023, 1/4 days) and on H1 minival (−0.059 [−0.098, −0.023], 0/5).
- Explicit alignment never helped. TLMA versus its parent on pooled M1 is +0.003 [−0.017, +0.024]; GRU + TLMA versus GRU is −0.008 [−0.032, +0.014].

Full tables: [results/summary_test.md](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/results/summary_test.md), [results/summary_minival.md](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/results/summary_minival.md), [results/summary_dev.md](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/results/summary_dev.md).

## Method: what makes this trustworthy
- Every number in the README is regenerated from CSVs in `results/` by [scripts/summarize.py](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/scripts/summarize.py), and CI fails if the committed tables drift from the committed rows. Each row records the git SHA that produced it.
- The evaluation compares against a per-day-normalised baseline (FALCON's zero-shot reference already normalises per day), not only against raw frozen decoding.
- All hyperparameters are selected on held-in dev days only, via [scripts/dev_sweep.py](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/scripts/dev_sweep.py); selected values are in [configs/frozen_config.json](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/configs/frozen_config.json).
- Reference check against the paper: H1 zero-shot WF on held-in minival scores 0.194 here versus 0.195 in the FALCON repo ([results/check_reference.txt](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/results/check_reference.txt)). Other checks that do not match are listed in the README, including the simplified NoMAD (−0.040 here versus 0.49 ± 0.03 published).
- Paired comparisons of each method against its direct parent, and seed SDs for stochastic methods.
- The repo states its leakage and forking paths: H1 and M1-A test days were already seen when round-2 numbers were produced, so those numbers are not blind. The minival protocol scores the same days that dev selection used, on different bins.
- `run_experiments.py` refuses to run on uncommitted code.

## Limits
- Small n: each monkey has 3-4 test days, pooled M1 has 7 days from two animals, H1 minival has 5 days. Percentile bootstraps over 5-7 units are optimistic.
- The local split is uninformative on H1: the total-variation distance between per-DoF variance shares is 0.39 on H1 versus 0.11 on M1-A ([results/behaviour_shift.json](https://github.com/sandeepvijayarao09/falcon-stability/blob/main/results/behaviour_shift.json)), so H1 conclusions rest on the minival protocol, where drift is only 1-7 days.
- The NoMAD-style method is a simplified re-implementation and is unstable across seeds (M1-A test seed SD 0.44), so no conclusions are drawn from it. Normalisation statistics are a known confound for absolute numbers.
- Nothing has been submitted to the EvalAI leaderboard, so there is no held-out H1 number. H2 (handwriting) was not run and CycleGAN was not implemented.

## Reproduce

Commands from the repo README (data download is about 16.5 GB; full runs take about 3 hours on a laptop CPU):

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.lock && uv pip install --python .venv/bin/python --no-deps -e .
.venv/bin/python scripts/get_data.py h1 m1 m1b m2
.venv/bin/python scripts/check_reference.py
for t in h1 m1 m1b m2; do .venv/bin/python scripts/dev_sweep.py --task $t --select; done
for s in test minival dev; do for t in h1 m1 m1b m2; do .venv/bin/python scripts/run_experiments.py --task $t --split $s; done; done
.venv/bin/python scripts/diagnose_behaviour.py && .venv/bin/python scripts/summarize.py
.venv/bin/python -m pytest -q
```

[Source repo](https://github.com/sandeepvijayarao09/falcon-stability)
