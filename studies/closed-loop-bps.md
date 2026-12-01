---
title: Closed-loop BPS harness
repo: https://github.com/sandeepvijayarao09/closed-loop-bps
area: BCI decoding
status: full
question: Does offline decoding accuracy predict closed-loop cursor control in a brain-computer interface (BCI) simulation?
headline: Offline R² did not rank closed-loop bits per second (BPS): GRUs had the best R² (0.845–0.881) but scored 0.47–0.79 BPS, while a lag-augmented Kalman filter (R² 0.553) scored best at 3.07 BPS against a 9.24 BPS simulator ceiling.
---

# Closed-loop BPS harness

**Question.** Brain-computer interface (BCI) decoders are usually chosen by offline accuracy (R²), but users care about closed-loop control. This study asks whether offline R² predicts closed-loop bitrate in bits per second (BPS), and if not, why.

## Setup
- Data: real monkey motor-cortex recordings from the Neural Latents Benchmark. MC_Maze (182 units, 20 ms bins) is the main dataset. MC_RTT is a replication.
- MC_Maze split: 1,567 / 335 / 336 train / val / test trials, chronological (not the benchmark's interleaved split).
- Decoders compared: Kalman filter (KF), ReFIT-KF, lag-augmented KF (KF-lag), Wiener filter, GRUs of five sizes (GRU-16 to GRU-256), plus lag-0, continuous-training and ReFIT-GRU variants. An oracle (decoded = true intent) gives the ceiling.
- Closed loop: a simulated user steers a simulated Webgrid task by watching the decoded cursor. Score is BPS.
- Evaluation: 40 two-minute sessions per decoder, the same seeds for every decoder, mean with 95% bootstrap confidence interval (CI). Click mode on a 12×12 grid.
- Every decoder also runs in a dependency-free C++ loop on 20 ms bins.

## Results

| Decoder | R² test (95% CI) | Simulated BPS, click (95% CI) |
|---|---|---|
| KF | 0.216 [0.193, 0.238] | 2.46 [2.39, 2.53] |
| KF-lag | 0.553 [0.532, 0.571] | 3.07 [2.97, 3.16] |
| Wiener | 0.654 [0.638, 0.668] | 1.65 [1.56, 1.75] |
| GRU-16 | 0.845 [0.832, 0.856] | 0.79 [0.72, 0.86] |
| GRU-64 | 0.853 [0.834, 0.869] | 0.75 [0.66, 0.84] |
| GRU-256 | 0.881 [0.865, 0.893] | 0.59 [0.51, 0.67] |
| Oracle | n/a | 9.24 [9.20, 9.28] |

Controls that probe why the GRUs lose (BPS, 95% CI):

| Control | Result |
|---|---|
| GRU-64 trained on real spikes vs simulated spikes | 0.75 [0.66, 0.84] vs 2.15 [1.99, 2.29] |
| Wiener trained on real vs simulated spikes | 1.65 [1.56, 1.75] vs 2.56 [2.41, 2.70] |
| MC_RTT, GRU-16 vs KF | 2.38 [2.24, 2.53] vs 2.61 [2.53, 2.68] |
| MC_RTT, KF-lag | 3.18 [3.06, 3.30] |

- Offline ranking is GRU > Wiener > KF-lag > KF. Closed-loop ranking is KF-lag > KF > Wiener > GRUs. Paired differences vs the KF: KF-lag +0.61 [0.50, 0.72]; Wiener −0.81 [−0.92, −0.69]; every trial-trained GRU between −1.67 and −1.99, all CIs excluding 0.
- Two causes were measured. First, simulator mismatch: when decoders are trained on the simulator's own spikes, the Wiener filter and GRU-64 gain about 0.9–1.4 BPS and the KFs do not move. Second, distribution shift: on MC_RTT (continuous reaching), GRU-16 trails the KF by 0.22 BPS, against 1.67 on MC_Maze.
- The ranking also depends on the simulated user. Orderings among KF, KF-lag, ReFIT-KF and Wiener flip between user models; the trial-trained GRUs are last in every user model tested.
- ReFIT-KF loses to the KF under the adaptive user because of the label heuristic. With true-intent labels it beats the KF (+0.31 [0.23, 0.40]). Masking target-switch bins made no measurable difference.

## Method: what makes this trustworthy
- All selection (decode lag, Wiener history and ridge, GRU early stopping, per-decoder gains) is done on validation or calibration seeds. Calibration seeds are disjoint from evaluation seeds.
- Common random numbers: each evaluation seed fixes the target sequence and every noise stream, so paired differences between decoders are tight.
- One causal code path: `predict()` loops the same `step()` the simulator and the C++ port use, and a test checks causality.
- Confound controls rather than a single story: decoders trained on simulated spikes, an MC_RTT replication, user-model ablations, and ReFIT label ablations, each with CIs.
- Simulator fidelity is measured against the real neurons (firing rate 3.24 vs 3.38 Hz real; 20 ms Fano factor 1.04 vs 1.01) and reported where it fails.
- A held-command probe is labelled circular and descriptive. An earlier KF underfit was found and fixed, and the README says so.
- The C++ decoders reproduce Python outputs to ≤ 2.8e-6 relative error, and 25 tests run on synthetic data in CI.
- Every number is regenerated from committed JSON in [`results/`](https://github.com/sandeepvijayarao09/closed-loop-bps/tree/main/results).

## Limits
- Absolute BPS here is not comparable to published human numbers from BrainGate or Neuralink. Read every ranking as a statement about this simulator.
- The simulator uses velocity-tuned Poisson units. It has no rotational or preparatory dynamics, and it is easier than reality for the Kalman filters and harder for history and recurrent decoders.
- The simulated user adapts only to the cursor's gain, and the human-speed row is a stand-in, not a model of a person using a BCI.
- MC_RTT is small (10.8 min, 225 training windows), so its offline CIs are wide. The repo says offline accuracy misleading closed-loop control is not a new finding; the contribution is the harness and diagnostics.

## Reproduce
The README documents the commands. Full pipeline (about 60 minutes on an M-series MacBook, CPU only; downloads MC_Maze at 691 MB and MC_RTT at 50 MB):

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.lock
./run_all.sh
```

Tests on synthetic data, no download:

```bash
.venv/bin/python -m pytest -q tests
```

Results: [results/](https://github.com/sandeepvijayarao09/closed-loop-bps/tree/main/results). Pipeline script: [run_all.sh](https://github.com/sandeepvijayarao09/closed-loop-bps/blob/main/run_all.sh). Decoders: [cbps/decoders.py](https://github.com/sandeepvijayarao09/closed-loop-bps/blob/main/cbps/decoders.py).

[Source repo](https://github.com/sandeepvijayarao09/closed-loop-bps)
