---
title: spike-edge: spike detection under implant-like limits
repo: https://github.com/sandeepvijayarao09/spike-edge
area: BCI decoding
status: full
question: Does a tiny int8 classifier on a gated, integer-only front-end detect real spikes better than a tuned threshold, at implant-like compute and bandwidth?
headline: On 20 real paired ground-truth cells with frozen models, gated int8 MLP-8 beat the tuned threshold on 16/20 cells (mean Δrecall +0.025 [+0.013, +0.038], p = 0.001), but against a per-electrode oracle threshold the gain shrinks to +0.008 [−0.001, +0.017].
---

# spike-edge: spike detection under implant-like limits

**Question.** Can a small int8 classifier, run only on candidates from a −3σ gate, recover more real spikes than a tuned threshold detector? And does it do so within a compute and bandwidth budget that an implant could afford?

## Setup
- Pipeline: integer-only band-pass front-end, a −3σ gate, then an int8 classifier on gate candidates. The C version matches the Python bit for bit.
- Real data (frozen models, never tuned on it): 20 cells over 77 electrodes. 19 are mouse retinal ganglion cells (Yger et al. 2018, all recordings) and 1 is a rat cortical cell (Marques-Smith et al. 2018).
- Baselines: threshold at −4.5σ, threshold with k tuned, threshold with k and dead time tuned, NEO with C tuned, int8 logistic regression (`lin32`) and a fixed matched filter (`tmpl`) on the same gate candidates.
- Learned models: `mlp8` (264 MACs), `cnn4` (592 MACs), `cnn8` (1760 MACs), trained in float then quantised to int8.
- Primary comparison is label-free: the classifier is set to the tuned threshold's event count on the unlabelled calibration segment, then recall is compared at that event budget.
- Synthetic data: 32 held-out channels × 30 s per SNR level for detection. Bandwidth tests use 32-channel arrays, 300 s each, 3 seeds.

## Results

| Comparison (20 real cells, Δrecall vs tuned threshold) | MLP-8 | Logistic | Matched filter |
|---|---|---|---|
| Label-free rate-matched (primary) | +0.025 [+0.013, +0.038], 16/2/2, p=0.00131 | -0.017 [-0.047, +0.011], 10/2/8, p=0.815 | +0.014 [-0.003, +0.029], 14/3/3, p=0.0127 |
| Oracle matched rate | +0.008 [-0.001, +0.017], 7/11/2, p=0.18 | -0.033 [-0.061, -0.008], 4/6/10, p=0.18 | -0.004 [-0.019, +0.009], 6/10/4, p=0.754 |

Wins/ties/losses use a ±0.01 band. Intervals are 95% bootstrap CIs over cells.

- The deployable win is real but modest. The repo's own reading is that most of it is robustness to a threshold that cannot be re-tuned without labels, not detection no threshold could match.
- The gain grows as SNR falls: real-signal mixes with measured SNR 0–3.5 average +0.106 for MLP-8 (77 conditions), and 5.5–99 averages +0.012 (40 conditions).
- Logistic regression loses to the threshold on 8/20 cells (worst −0.185). MLP-8 does not show that failure, which is where the nonlinearity pays off. On synthetic data, though, logistic regression and the matched filter come within 0.01–0.04 F1 of MLP-8, and CNNs up to 1760 MACs add nothing.
- Cost: classifier runs on about 49 candidates/s per channel, so MLP-8 costs 13 kMAC/s per channel. For 1024 channels that is 325 Mops/s total, 307 of them the front-end. State is 136 KiB of SRAM plus 364 B of shared weights.
- Bandwidth (synthetic): learned counts cost 49 b/s/ch with an adaptive arithmetic coder and decode velocity at R² 0.780, against 0.748 for the tuned threshold. 8-bit spike-band power reaches 0.797 but costs 270 b/s.

## Method: what makes this trustworthy
- Real-data models are frozen; the cell is the unit of analysis, with a bootstrap CI over cells and a two-sided sign test.
- The primary comparison is label-free and deployable. An oracle comparison with labelled threshold tuning is reported next to it, and it is the weaker result.
- All baselines are tuned on a validation split, never on test. Synthetic test channels use disjoint seeds.
- The SNR sweep first used same-recording noise donors, which raised SNR (e.g. 7.8 → 12.0) because the noise was anti-correlated (ρ ≈ −0.65). The repo switched to cross-recording donors (|ρ| ≤ 0.07) and documents the fix.
- C pipeline is bit-exact with Python on 77/77 native real electrodes. CI runs tests with the C harness under UBSan and size-checks for Cortex-M4.
- Precision is not claimed: only one cell per recording is labelled, so detectors are compared on recall at equal event rate.

## Limits
- Real data is mostly retina; cortex is n = 1. Four candidate cortical cells could not be downloaded (Google Drive quota), and two were too faint.
- Training and every synthetic operating point come from the author's own simulator. The synthetic F1 gaps are much larger than the real ones.
- Against an oracle-tuned threshold the MLP advantage (+0.008) is not significant. The label-free comparison assumes the threshold's event count is a sensible budget.
- No hardware was run: M4 cycles and ASIC energy are estimates, and the 0.1–1.0 pJ/op figure is an assumption. Decoding is a toy (cosine tuning, linear decoder, synthetic data).

## Reproduce
From the repo's README:

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv -r requirements-lock.txt && uv pip install -p .venv --no-deps -e .
make all     # detection (~10 min) → reduction (~4 min) → embedded → report; all seeds fixed
make real    # fetches all of Yger 2018 (~31 GB, MD5-checked) + Marques-Smith cortical cells (streamed) into data/, then evaluates
make test    # unit tests + C-vs-Python bit-exactness against the committed headers (no torch)
```

Results tables are generated by [scripts/04_report.py](https://github.com/sandeepvijayarao09/spike-edge/blob/main/scripts/04_report.py) from [results/](https://github.com/sandeepvijayarao09/spike-edge/tree/main/results). Full write-up: [README.md](https://github.com/sandeepvijayarao09/spike-edge/blob/main/README.md).

[Source repo](https://github.com/sandeepvijayarao09/spike-edge)
