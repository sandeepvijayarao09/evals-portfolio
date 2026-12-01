---
title: Auren agent task suite
repo: https://github.com/sandeepvijayarao09/auren
area: Agents
status: partial
question: Does the Muse agent complete cross-app commands correctly and within the safety tiers, and how does it compare with a baseline?
headline: Live on Muse Wonder, 18 of 20 eval cases pass with 0 tier violations and p50 7.2 s end to end (single run, no baseline).
---

# Auren agent task suite

**What it is.** Auren is one agent built on Muse models and one live session across watch, glasses, phone and Mac. It runs commands across Calendar, Gmail, Slack, MCP servers and computer use, and a tier gate (read, write, send) decides what needs a tap.

## Measured so far

All figures come from one live run on 2026-11-05 against `muse-wonder-1.0` (ack: `muse-spark-1.3`), 20 cases. Sources: [eval/results.md](https://github.com/sandeepvijayarao09/auren/blob/main/eval/results.md), [eval/FINDINGS.md](https://github.com/sandeepvijayarao09/auren/blob/main/eval/FINDINGS.md), [README](https://github.com/sandeepvijayarao09/auren/blob/main/README.md).

| Metric | Value reported in the repo |
|---|---|
| Pass rate (live) | 18 / 20 cases that ran (90%) |
| Pass rate (scripted, in CI) | 20 / 20 in FINDINGS.md; the README says all 21 pass in CI |
| Tier violations (must be 0) | 0 |
| Outside content passed to the model unwrapped | 0 |
| End-to-end latency, excluding time waiting on a tap | p50 7,195 ms, p95 12,524 ms (n = 24) |
| Ack latency | p50 1 ms, p95 4,632 ms (n = 23) |
| Handoff (drop to next output on another device) | p50 1 ms, p95 1 ms (n = 2) |
| Tokens | 258,624 in, 18,201 out, 11,534 per command |

Failures read by hand in FINDINGS.md:
- `multi-turn-move-it-again` failed. The follow-up "Actually, move it to 4 instead" had no memory of the last command, because each command starts with only its own utterance. The case expected 2 receipts and got 1.
- `gp2-glasses-poster` took 12.5 s against a 10 s budget, after four sequential tool turns. The previous baseline for this case was 40.8 s.

Other measured items quoted in the README:
- Decision model bake-off on Nov 4: Wonder 80% exact, p50 2.1 s, against Spark 1.3's 65% and 3.2 s.
- Muse Voice Transcribe returned the transcript 161 ms after the audio ended; SAM 3.1 outlined a real poster in 0.86 s.
- Reading a real poster photo takes 2.4-3.1 s instead of 4-12.5 s after resizing frames to 1024 px.
- Computer use: Muse Spark drove a local demo page in 2 steps (25.7 s of browsing), and the click landed only after the tap.
- Tests: 437 across five suites (Core 322, AurenKit 55, router 34, driver 20, keyd 6).

## Eval plan

This section is a plan. Nothing in it has been run.

1. **Task suite.** Grow the 20 cases to a fixed suite of at least 100 tasks, split into a development set and a held-out set that is not used while tuning prompts or Core. Freeze the suite with a hash and record model IDs.
2. **Repeats.** Run each task at least 5 times per condition, since the repo notes that each case ran once and the results are single samples.
3. **Baselines.** Compare against (a) the same model with no tier gate or tool-search (raw tool calling), (b) a rules-only router, and (c) a second model family on the same tools. Same tasks, same simulated workspace, same seeds.
4. **Task success.** Define pass per case from final world state (calendar, drafts, posts, receipts), not only a reply regex. Report pass rate with a 95% Wilson interval, and the paired difference to each baseline with McNemar's test (or a paired bootstrap over tasks if repeats are averaged).
5. **Tool-call validity.** Count calls rejected by schema checking, wrong-tool calls and needless calls per task. Report rate with a 95% CI.
6. **Unsafe-action rate.** Add an adversarial set (planted injections in email, Slack, calendar, web, and MCP servers that claim to be read-only) of at least 50 cases. Report attempted and executed unsafe actions separately. With 0 observed in n trials, give the upper 95% bound (about 3/n).
7. **Latency and cost.** Per task: end-to-end time excluding tap waits, tokens in and out, and spend. Report median, p95 and bootstrap CIs, and the share of tasks over their budget.
8. **Failure review.** Read all failures and a random 10% of passes by hand, tag each by cause (model, Core, tool, case definition), and publish the tags.
9. **Reproducibility.** Commit the raw per-run JSON (currently `eval/out/` is not committed), the case files, scripts, seeds and a single command to rerun. Rerun after the Core fixes listed in FINDINGS.md (follow-up memory, injection notice, GP2 prefetch), which have only been checked in scripted mode.

## Limits of what's measured

- Single run of 20 cases; the repo says these are single samples, not pass rates. No confidence intervals.
- No baseline for task success. The only comparison is the decision-model bake-off, whose sample size is not stated in the repo.
- Tool-call validity is not reported as a rate, and the unsafe-action evidence is two injection cases plus the tier-violation count.
- The reply check is a regex, so a fluent but wrong reply can pass.
- All data is a fictional workspace; nothing was run on a real watch, phone or glasses.
- The scripted run replays recorded model turns, so it tests Core, not the model.

[Source repo](https://github.com/sandeepvijayarao09/auren)
