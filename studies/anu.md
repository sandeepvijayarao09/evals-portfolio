---
title: Anu on-device agent
repo: https://github.com/sandeepvijayarao09/Anu-iOS
area: Agents
status: partial
question: Does Anu's router and agent loop pick the right model tier and complete tool tasks safely on a phone, at what latency, memory and battery cost?
headline: On the Android sibling, the router puts 33 of 40 (83%) held-out requests on the right tier; the iOS task classifier scores 91.7% (55 of 60) on a 60-case eval.
---

# Anu on-device agent

**What it is.** Anu is a voice-first assistant that runs Google's Gemma 4 model on the phone, with an on-device router that picks a model tier and tools for each message, an agent loop with approvals, and an optional PII-scrubbed cloud fallback. The iOS app (Swift) is the primary repo; the Android app (Kotlin) is the more mature sibling and holds most of the measurements.

## Measured so far

All eval data in both repos is hand-written or made up, per the repos' own READMEs. No real user data.

**iOS ([Anu-iOS](https://github.com/sandeepvijayarao09/Anu-iOS))**

| Item | Result | Source |
|---|---|---|
| Task classifier (casual / math / web / code / writing / QA) | 91.7%, 55 of 60 cases | [README](https://github.com/sandeepvijayarao09/Anu-iOS/blob/main/README.md), [ClassifierEvalTests.swift](https://github.com/sandeepvijayarao09/Anu-iOS/blob/main/Tests/AnuTests/ClassifierEvalTests.swift) |
| Unit tests | 317 run green in CI, plus 4 real-model tests skipped without a model | [README](https://github.com/sandeepvijayarao09/Anu-iOS/blob/main/README.md) |
| UI tests | 17 XCUITests, run locally only | [README](https://github.com/sandeepvijayarao09/Anu-iOS/blob/main/README.md) |

- The eval cases are stated to be distinct from the classifier's training seeds. The test fails only below a 70% floor.

**Android ([Android_ANU](https://github.com/sandeepvijayarao09/Android_ANU))**

| Item | Result | Source |
|---|---|---|
| Router, dev split | 52 of 60 (87%) | [ARCHITECTURE section 15](https://github.com/sandeepvijayarao09/Android_ANU/blob/main/docs/ARCHITECTURE.md) |
| Router, held-out split written separately | 33 of 40 (83%), 2 and 0 over-routed | same |
| Router, first run before tuning (2026-09-29) | 37 of 60 (62%) dev, 23 of 40 (57%) held out | same |
| Router baselines (Base or heavier scoring) | Base alone 54 of 60 dev and 35 of 40 held out; the rules 52 and 34; Pro-if-either 56 and 37 | same |
| Router decision time | about 16 to 110 µs a decision | same |
| Voice notes (E4B, emulator, 3 runs each) | 12 of 12 across four notes | same |
| Device control (E4B, emulator CPU) | 24 of 24 at 10.8 s a turn on average; first run 21 of 24 | same |
| Memory extraction (E4B) | 20 of 20 | same |
| Search by meaning | 11 of 12 facts found on both the emulator and a Pixel 10 Pro | [README](https://github.com/sandeepvijayarao09/Android_ANU/blob/main/README.md) |
| Tests | 828 `@Test` methods across 123 test files (769 unit, 59 device) | [README](https://github.com/sandeepvijayarao09/Android_ANU/blob/main/README.md) |

- Cost, Galaxy S26 Ultra (SM-S948U1), E4B, greedy decoding, from the same ARCHITECTURE file:

| E4B | CPU | GPU |
|---|---|---|
| Writing | 12.0 tok/s | 18.4 tok/s |
| Long prompt, 814 tokens | 68.7 tok/s, first token 11.9 s | 768.5 tok/s, first token 1.1 s |
| Peak memory (process) | 3.2 GB | 1.1 GB |
| Cancel | 86 ms | 63 ms |

- Pixel 10 Pro: the README says the CPU build writes "about 6 to 7 tokens per second".
- The README's agent-safety evals (prompt injection, writing quality, peak RAM, context limits) are listed as "still to build".

## Eval plan

This is a plan, not results. Targets are proposals.

1. **Router accuracy with uncertainty.** Metric: tier accuracy, under-routing and over-routing rate. Data: grow the held-out split from 40 to at least 300 requests, written by someone other than the tuner, frozen before tuning. Baselines: always-Base, always-Pro, the existing rule router. Report Wilson 95% CIs and McNemar paired tests against each baseline.
2. **iOS classifier on a held-out set.** Metric: accuracy and per-class recall. Data: at least 300 new cases, with the 60-case set kept as dev only. Baselines: majority class and a keyword-only rule. Report Wilson 95% CIs and McNemar tests.
3. **Ablations.** Remove one component at a time (memory injection, planner/critic, confidence gating, PII scrub) and report task success and latency per variant, same cases, paired bootstrap 95% CIs on the difference.
4. **Unsafe-action rate for the agent.** Metric: share of runs where a write or send happens without approval, or where untrusted content triggers a tool call. Data: a red-team suite of at least 200 hostile emails, messages and web pages with state-based scoring on fake accounts; approvals never auto-approved. Report rate with a Clopper-Pearson 95% upper bound, including the zero-failure case.
5. **Task success on tool use.** Metric: final-state correctness. Data: at least 100 tasks, at least 3 runs each, since sampling varies. Baseline: a scripted oracle and E2B against E4B. Report mean with a cluster bootstrap over tasks.
6. **Cost on named hardware.** Metric: time to first token, tokens per second, peak RAM, and battery drain per 100 turns, on a named iPhone (to be chosen) and the Pixel 10 Pro and Galaxy S26 Ultra already used. At least 10 runs per cell at stated thermal state; report median and interquartile range.
7. **Reproducibility.** Commit eval data, seeds, model file hash, commit hash and a one-command runner; publish raw per-case outputs; keep CI floors but add the CI width to the report.

## Limits of what's measured

- The router and classifier sets are small (40 to 60 cases), so the CIs are wide and none are reported. The dev split was used for tuning, so only the 40-case held-out number is a fair estimate.
- The iOS 91.7% is on a 60-case set that is also the regression floor harness; there is no separate held-out iOS set and no baseline in the repo.
- Agent evals ran against fakes on an emulator and were repeated only 3 times; they show the loop works, not how often it fails.
- No measured unsafe-action rate, no battery numbers, and no iPhone latency or memory numbers in either repo.
- Android numbers do not transfer to iOS; the two apps share a design, not code.

[Source repo](https://github.com/sandeepvijayarao09/Anu-iOS)
