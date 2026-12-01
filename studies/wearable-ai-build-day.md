---
title: Wearable AI Build Day: EMG gesture model speed vs accuracy
repo: https://github.com/sandeepvijayarao09/wearable-ai-build-day
area: Inference efficiency
status: partial
question: How much faster and smaller can Meta's wrist-EMG gesture model get on a named CPU before its mean CLER on held-out test users rises by more than a set tolerance?
headline: Meta's pretrained baseline scores a mean CLER of 0.1819 on all 10 test users, and INT8 LSTM + Linear is 2.3× faster on Colab (0.0791 vs 0.0745 quick CLER) but 8× slower on a MacBook M5 Pro.
---

# Wearable AI Build Day: EMG gesture model speed vs accuracy

**What it is.** A one-day build starter for gesture recognition from wrist EMG (16 channels at 2 kHz), using Meta's generic-neuromotor-interface model (a conv layer plus a 3-layer LSTM, 9 gestures). Teams reproduce the baseline, make the model smaller and faster, and build a web demo. The metric is CLER (lower is better). License: Meta's data, code and weights are CC BY-NC 4.0, so everything here is non-commercial use only.

## Measured so far

All numbers below are from the repo's [README](https://github.com/sandeepvijayarao09/wearable-ai-build-day/blob/main/README.md) and [results/baseline_10users.csv](https://github.com/sandeepvijayarao09/wearable-ai-build-day/blob/main/results/baseline_10users.csv).

**Baseline accuracy (pretrained checkpoint, test users the model was not trained on)**
- All 10 test users (the official baseline): mean CLER 0.1819, gesture accuracy 81.8%.
- 3-user small subset (000, 001, 002): mean CLER 0.1197 (0.1330 / 0.1106 / 0.1156).
- Per user CLER: 000 0.133, 001 0.111, 002 0.116, 003 0.243, 004 0.113, 005 0.136, 006 0.063, 007 0.099, 009 0.401, 010 0.404. Users 009 and 010 are much harder than the rest.
- The README says the 0.1819 figure was checked three ways on Nov 16: `emg_kit.evaluate`, Meta's Lightning `trainer.test` (0.18190), and Meta's own integration-test expectation.
- CLER does not count missed or invented gestures. On user_001's full session, 452 of 1,181 gestures were never detected, while CLER was only 0.111.

**Size and latency (3 users, 1 thread)**

| Model | Machine | Mean CLER | Size | ms per prediction |
|---|---|---|---|---|
| Baseline fp32 | MacBook M-series | 0.1197 | 25.9 MB | 12.5 |
| INT8 dynamic (LSTM + Linear) | MacBook M-series | 0.1275 (+0.78 pts) | 7.1 MB | 99.2 (8× slower) |

| Machine | fp32 ms | INT8 ms | INT8 CLER change |
|---|---|---|---|
| MacBook M5 Pro (`qnnpack`) | 12.5 | 99.2 (8× slower) | +0.78 pts |
| Colab CPU, 2 vCPU Xeon (`fbgemm`) | 144.9 | 60.5 (2.4× faster) | +0.49 pts |

**Quick-mode scoreboard on Colab (first 5 minutes of each test user, 1 thread)**
- Baseline: 0.0745 quick CLER at 156.8 ms.
- INT8 LSTM + Linear: 0.0791 (+0.46 pts) at 68.2 ms (2.3× faster).
- INT8 LSTM only: 0.0853 (+1.08) at 74.4 ms.
- INT8 Linear only: 0.0745 at 152.2 ms.

**Resources (measured Nov 16)**
- One prediction (1 s EMG, 1 thread): 12.5 ms on MacBook M5 Pro, 145 ms on Colab CPU.
- Peak RAM: 2.8 GB on MacBook M5 Pro, 2.0 GB on Colab CPU.
- Baseline on all 10 users: 4.2 min on MacBook M5 Pro (the README also says about 4.5 minutes on a laptop CPU).

## Eval plan

This section is a plan, not results. None of it has been run.

1. **Question as a number.** Median ms per prediction (1 s EMG, batch 1, 1 CPU thread) and model size in MB, at a CLER cost no more than a pre-set tolerance X points above the 0.1819 baseline on all 10 test users. Fix X before looking at results.
2. **Baselines that could win.** fp32 baseline; INT8 LSTM + Linear; INT8 LSTM only; INT8 Linear only; plus at least two non-quantization options (for example pruning, a smaller hidden size with retraining, or ONNX / other runtime export). Report any option that beats the fp32 baseline on speed at equal CLER, and say so if none does.
3. **Held-out data.** Use the 10 test users only; no tuning on them. Pick compression settings on a separate set of training-side users, kept apart from the test users. Do not use quick mode (5 minutes per user) for the final claim. Quick numbers only compare with other quick numbers.
4. **Sample size, stated.** Report n = 10 users, and the number of gestures per user (the CSV has this column). Treat the user as the unit; gestures within a user are not independent.
5. **Uncertainty and paired tests.** Per-user CLER is already available for the baseline. For each variant, compute the per-user CLER difference against baseline, then report the mean difference with a 95% bootstrap CI over users (resample users, 10,000 draws). Use a paired Wilcoxon signed-rank test over users. With 10 users, say plainly that the interval will be wide, and also report the result with users 009 and 010 excluded and included.
6. **Metric coverage.** Add missed-gesture rate and extra-gesture rate (via `match_events`) next to CLER, since CLER ignores both. A model that detects fewer gestures could look better on CLER alone.
7. **Ablations.** Quantize LSTM only, Linear only, both (already run in quick mode; rerun on full data). Add: calibration choice for static quantization, backend (`qnnpack` vs `fbgemm`), thread count (1 vs more), chunk length for LSTM state carry-over.
8. **Cost on named hardware.** For every variant, on each of: the judging laptop (named model and chip), MacBook M5 Pro, and Colab 2 vCPU Xeon. Report median and p95 latency over at least 200 timed runs after warm-up, peak RAM, and on-disk size. State the PyTorch version and backend.
9. **Reproducibility.** Commit one results file per variant (CSV with per-user CLER, size, latency, hardware, PyTorch version, git commit, seed). Add a single command (`speed_report.py`) that regenerates the table, and record the checkpoint hash.

## Limits of what's measured

- The only full 10-user result is the fp32 baseline. Every INT8 number comes from 3 users or from quick mode (first 5 minutes of each user), not the full test data.
- No confidence intervals, no paired tests, and no repeated-run latency spread are reported anywhere in the repo's text files. Latency is given as single values.
- INT8 results depend on the chip and backend: faster on Colab Xeon, slower on MacBook M5 Pro. No result covers other hardware.
- With 3 test users the INT8 CLER changes (+0.78 and +0.49 pts) are smaller than the gap between users (0.063 to 0.404), so they are not shown to be real differences.
- CLER leaves out missed and invented gestures, so a low CLER does not mean most gestures are caught.
- The "judging machine" scoring and the tolerance X are not set in the repo, so no final ranking exists.
- Results use Meta's data and model under CC BY-NC 4.0; they are for non-commercial use only.

[Source repo](https://github.com/sandeepvijayarao09/wearable-ai-build-day)
