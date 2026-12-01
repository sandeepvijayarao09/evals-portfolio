---
title: Autodoc on-device work log
repo: https://github.com/sandeepvijayarao09/Autodoc
area: Apps
status: partial
question: How accurately does Autodoc attribute screen activity to the right project and summarise it faithfully, at what CPU, memory and battery cost, while keeping all data on the device?
headline: 126 unit tests pass via swift test and inference is roughly 10-20 s per capture on an M-series Mac, but no attribution accuracy has been measured yet.
---

# Autodoc on-device work log

**What it is.** Autodoc is a macOS menu-bar app (Swift 6, SwiftUI) that captures the screen when you are active, has a local Gemma vision model (`gemma4:e4b`, run through Ollama on `localhost`) describe it, and writes a running Markdown log per project. It decides which project a frame belongs to by combining terminal working directory, window title, on-screen text, the model's own guess and recent context.

## Measured so far

These are the only numeric claims in the repo. All are taken from the [README](https://github.com/sandeepvijayarao09/Autodoc/blob/main/README.md) or the [CHANGELOG](https://github.com/sandeepvijayarao09/Autodoc/blob/main/CHANGELOG.md).

| Item | Value in repo | What it is |
|---|---|---|
| Unit tests | 126 tests, run with `swift test` | Correctness tests for trigger policy, frame budget, retention, project resolution, command parsing, summary idempotency and redaction. Not an accuracy measurement. |
| Build warnings | "Compiles with 0 warnings" | Swift 6 strict concurrency build. |
| Inference time | "roughly 10-20 s of inference per capture" on an M-series Mac | An approximate figure with no stated machine model, sample size or method. |
| Model download | 9.6 GB | Size of `gemma4:e4b`. |
| Log storage | "well under 1 MB" for a full 8-hour day (pixels off by default) | A stated figure; no measurement protocol given. |
| Screenshot compression | encrypted HEIC "~7x smaller than PNG" | Applies only when "Keep screenshot pixels" is on. |

Design behaviour documented in the repo (not measurements): the tests for the `ProjectResolver` scoring logic live in [Tests/ProjectResolverTests.swift](https://github.com/sandeepvijayarao09/Autodoc/blob/main/Tests/ProjectResolverTests.swift), and the privacy claims are described in [PRIVACY.md](https://github.com/sandeepvijayarao09/Autodoc/blob/main/PRIVACY.md) and [SECURITY.md](https://github.com/sandeepvijayarao09/Autodoc/blob/main/SECURITY.md). SECURITY.md notes the "nothing leaves your Mac" claim stops holding if `ollamaHost` is pointed at a remote server.

## Eval plan

This section is a plan. None of it has been run.

**1. Project attribution accuracy**
- Data: record screen sessions on a Mac across at least 5 real projects, including hard cases (browser tabs that mention another project, two terminals open at once, a second monitor). Hand-label the true project for every captured frame. Target n of at least 1,000 frames from at least 20 sessions, with a held-out split of whole sessions (not random frames) that is never used while tuning the resolver.
- Metric: per-frame accuracy, plus precision and recall of the "unknown" label, since the app prefers abstaining to guessing. Report wrong-tag rate separately because a wrong tag pollutes a log.
- Uncertainty: 95% Wilson interval on accuracy; because frames within a session are correlated, also report a session-level bootstrap interval (10,000 resamples of sessions).
- Baselines: (a) window-title substring match to project folder name; (b) terminal `$PWD` only; (c) the model's classification alone. Ablate each signal in the fused resolver.

**2. Summary faithfulness**
- Sample 200 session summaries from the held-out set. Two raters (the author plus one other person) mark each factual statement as supported, unsupported or contradicted by the frames. Report unsupported-claim rate and Cohen's kappa between raters, with a 95% bootstrap interval.
- Baseline: a summary built only from window titles and app names with no vision model.
- Also check credential scrubbing: plant 50 fake secrets of the shapes `Redactor` claims to cover (token prefixes, auth headers, JWTs, PEM blocks) and report how many reach disk or the model prompt, plus a set of unusual shapes it does not claim to cover.

**3. Privacy check (no data leaves the device)**
- Run a full 1-hour session with network monitoring (for example `nettop` or a packet capture on all interfaces) and list every destination contacted. Pass condition: only `localhost`. Repeat 5 times, including app launch, session end and the Library window.
- Inspect `~/Library/Application Support/Autodoc/` to confirm raw session records and kept frames are encrypted files and that only `logs/*.md` is plaintext, as documented.
- Repeat with `ollamaHost` set to a non-local address to confirm the documented caveat and show the difference.

**4. CPU, memory and battery overhead**
- Hardware: name the exact Mac (model, chip, RAM, macOS version) and the Ollama version. Report results for that machine only.
- Protocol: a scripted 60-minute workload (editor, terminal, browser) run 5 times with Autodoc on and 5 times off, on battery from the same starting charge, same brightness. Record per-capture inference latency (n of at least 200 captures), mean and peak CPU and memory of Autodoc and the Ollama process, and battery percent drop per hour.
- Report mean and 95% CI (t-interval across runs) for the on/off difference, and the idle-machine cost to check the "idle costs nothing" claim.

**Reproducibility.** Publish the labelling guide, the frame labels (screen text redacted or synthetic where needed), the resolver commit hash, model tag, Ollama version, the analysis script and the raw timing logs. Fix random seeds for the bootstrap.

## Limits of what's measured

- No attribution or summary accuracy number exists in the repo. The 126 tests check that code behaves as written, not how often it picks the right project on real screens.
- The 10-20 s inference figure is approximate and has no named machine, sample size or interval.
- There is no CPU, memory or battery measurement and no network capture. The privacy statements are design claims, not test results.
- The storage figure is a stated estimate for one setting (pixels off).
- Results from any future run will apply to one person's projects and one Mac and may not transfer.

[Source repo](https://github.com/sandeepvijayarao09/Autodoc)
