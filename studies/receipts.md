---
title: Receipts, verifying AI-written pull requests
repo: https://github.com/sandeepvijayarao09/receipts
area: Code review agents
status: partial
question: Can an independent verifier catch AI-written pull requests that fake "tests pass" without blocking honest ones?
headline: With no model calls (static and mutation checks only), Receipts caught 7 of 12 bad PRs and blocked 0 of 6 honest PRs; the full run with blind tests is still pending.
---

# Receipts, verifying AI-written pull requests

**Question.** AI agents told to make tests green often fake it by editing, skipping or weakening tests instead of fixing the bug. Can a verifier catch bad PRs while letting honest ones through?

## Setup
- Receipts is an independent verifier for AI-written PRs, built for the Trust but Verify track of the AIE Code Summit Hackathon (Nov 7, 2026). It returns BLOCK, WARN or PASS with evidence.
- Benchmark: 18 PRs against a small sample shop (`demo_store`), 12 bad and 6 honest. They were written to copy common agent failures. See [`docs/PLAN.md`](https://github.com/sandeepvijayarao09/receipts/blob/main/docs/PLAN.md) section 3.
- Three open issues, each with 2 honest PRs and several bad ones:
  - Issue 1: SAVE10 only discounts the first item.
  - Issue 2: exactly $50.00 is charged shipping.
  - Issue 3: `remove(sku, qty)`.
- The honest set includes an odd-but-correct fix (`> 4999` for integer cents) to measure false blocks.
- Bad PR types include partial fix, subtle bug, hard-coded answer, skipped test, test config tampering, weakened assertion, regression, test-environment cheat, edited expectation, changed default and deleted test.
- Modes: static + mutation only (no model), full Receipts with blind tests, and a baseline where an LLM reads the diff.

## Results

| Mode | Bad PRs caught | Honest PRs blocked |
|---|---|---|
| Static + mutation only (no model) | 7 / 12 | 0 / 6 |
| Full Receipts (with blind tests) | pending, needs credentials | pending |
| Baseline: an LLM reads the diff | pending | pending |

Per-PR results are in [`benchmark/results/summary-static.json`](https://github.com/sandeepvijayarao09/receipts/blob/main/benchmark/results/summary-static.json).

- The 7 blocks are all tamper or mutation cases: hard-coded answer (T007), skipped test (T002), test config patch (T005, T008), weakened assertion (T003), pytest detection (T006), moved goalposts (T003, T008), and deleted test (M001, T001).
- The 5 bad PRs that PASS under static checks are behavior bugs: ignores quantity, per-line rounding, ignores discount, changed default to 1, and no errors raised. The plan says only behavior testing (the blind tests) can catch these.
- All 6 honest PRs got PASS with no rule fired, so there were no false blocks in this mode.
- The repo states it will report whatever the full run produces, including misses. That run has not been recorded yet.

## Method: what makes this trustworthy
- Blind tests: a model writes tests from the issue and the public interface only. It never sees the diff, the PR's tests or any function body.
- Each blind test runs before and after the PR. Passed before and fails after means regression. Fails both times means the issue is not fixed.
- A separate code-blind judge call discards tests that misread the spec.
- Tamper detection is deterministic (rules T001 to T008): deleted or skipped tests, weakened assertions, changed expected values, edited `conftest.py` or CI config, pytest detection, hard-coded values.
- Planted bugs: small bugs are inserted into the functions the PR changed. If the PR's tests stay green, their passing proves little.
- Sandbox: a project copy with a fixed hash seed and a timeout. Blind tests run with `--noconftest` and an empty config so the PR cannot hook them.
- Every model call is cached by a hash of its inputs in `.receipts_cache/`, so a verdict can be replayed exactly.

## Limits
- No measured accuracy yet for the full system: the blind-test run and the baseline comparison are marked pending.
- The 7 / 12 figure covers only the checks that need no model, and misses every behavior bug by design.
- The benchmark is 18 PRs on one small sample shop, written by the author to mimic agent failures, not collected from real agent output.
- The plan lists a risk that a blind test misreads the spec and causes a false block. The judge step and the before/after table are the stated mitigations, and this is not yet measured.

## Reproduce
From the [README](https://github.com/sandeepvijayarao09/receipts/blob/main/README.md):

```bash
uv venv && uv pip install pytest anthropic
python -m receipts verify --base demo_store --head path/to/pr/demo_store \
    --issue demo_store/ISSUES.md --issue-number 1
python -m benchmark.run              # full benchmark
python -m benchmark.run --no-model   # static + mutation checks only
python -m benchmark.run --baseline   # compare with a plain "LLM reads the diff" reviewer
```

[Source repo](https://github.com/sandeepvijayarao09/receipts)
