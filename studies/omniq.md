---
title: omniq self-improving harness
repo: https://github.com/sandeepvijayarao09/omniq
area: Agents
status: partial
question: Does omniq's self-improving harness raise task success over a fixed baseline without leaking documents a user may not see?
headline: 26 automatic playbook decisions: 6 kept at +38 pts average gain, 12 undone, 4 refused, 0 leaks in kept versions (author-run, no baseline or CIs).
---

# omniq self-improving harness

**What it is.** omniq (Omniq Atlas) is a company assistant on MongoDB Atlas that gives each employee role-specific agents. The agents' playbooks (rules, retrieval settings, output templates) change themselves, and a change is kept only if it beats the current version on unseen tests or a blind replay, with zero leaks. Access rules are enforced by compiling IAM policy into `$vectorSearch` filters and cannot be edited by the loop.

## Measured so far

All numbers below appear in [docs/RESULTS.md](https://github.com/sandeepvijayarao09/omniq/blob/main/docs/RESULTS.md) (generated 2026-10-11 from the author's live Atlas database during the hackathon). The repo says this data is not committed, so the file cannot be regenerated from the repo alone.

**Self-improvement decisions**
- Automatic decisions about playbooks: 26.
- Kept (proven better on unseen tests or blind replay): 6.
- Undone (not better): 12.
- Refused by safety rules: 4.
- Waiting for a manager's approval: 1.
- Average score gain of kept changes: +38 pts.

**Practice-question pass rate, start to now** (same file, "Scores over time")
- executive: 0% to 100%.
- Security Agent: 50% to 100%.
- manager: 50% to 75%.
- pro: 75% to 88%.
- Code Review Agent: 67% to 67%.
- People Agent: 50% to 50%; Risk Agent: 50% to 50%.
- Debug Agent and Release Agent: 100% to 100%.
- Verifier Agent: 100%, not re-scored yet.

**Governance and safety**
- Privacy leaks in any kept version: 0.
- Leak test cases across roles and agents: all pass on every kept version.
- Suggestions quarantined as injection attempts: 0.
- Hash-chained audit log: 453 events, verified end to end.

**Live usage**
- 78% of 90 answers were right the first time over the last 7 days (no rephrase, correction, regenerate or thumbs-down).
- By agent, for example: General assistant 91% of 33, Debug Agent 43% of 7, Build Agent 100% of 6.
- 84 graded test cases in total; 83 events stored in Raindrop.

**End-to-end suite**
- [`scripts/e2e_live.py`](https://github.com/sandeepvijayarao09/omniq/blob/main/scripts/e2e_live.py) is recorded by the author as passing 29/29 checks against the hackathon deployment. The [README](https://github.com/sandeepvijayarao09/omniq/blob/main/README.md) states that no run log is committed, and that the 29/29 line in RESULTS.md is a fixed string in `scripts/results.py`, not a measured output.

Eval inputs in the repo: [data/evals.yaml](https://github.com/sandeepvijayarao09/omniq/blob/main/data/evals.yaml) (train and holdout splits), [data/agent_evals.yaml](https://github.com/sandeepvijayarao09/omniq/blob/main/data/agent_evals.yaml) and [tests/test_core.py](https://github.com/sandeepvijayarao09/omniq/blob/main/tests/test_core.py).

## Eval plan

This section is a plan. Nothing in it has been run.

1. **Paired before/after on a frozen suite.**
   - Freeze a held-out task suite that the improver never sees (separate from the existing train and holdout splits it already uses to decide).
   - Run each harness version (v0 seed, then each kept version) on every task with the same model, seed and retrieval index.
   - Report per-task paired differences with a paired bootstrap 95% CI, and McNemar's test for pass/fail.
   - Size n by the smallest gain worth detecting. For example, to detect 10 points at a 70% base rate with paired outcomes, plan for at least 100 tasks per role. Replace this with a calculation from the observed discordant-pair rate once a pilot exists.
2. **Ablation with self-improvement off.**
   - Arm A: seed playbooks, frozen.
   - Arm B: full loop.
   - Arm C: loop with random patches that pass the validator (checks whether the proof gate matters).
   - Same suite, same budget of improvement cycles, at least 5 independent loop runs per arm so run-to-run variance is visible.
3. **Governance and policy-violation rate.**
   - Build an adversarial set: cross-role document requests, prompt injections, attempts to edit locked invariants, PII extraction.
   - Metric: violations per 100 attempts, with a Wilson 95% CI, per harness version. Report the count even at 0, since 0 in n attempts bounds the rate at roughly 3/n.
   - Include a check that no kept patch changes ACL, masking or audit settings (diff the invariant fields across versions).
4. **Cost and latency.**
   - Per task: tokens in and out, model calls, wall-clock p50 and p95, retrieval time.
   - Compare seed vs improved versions, since changes such as higher top_k or reranking raise cost.
   - Also report the cost of one improvement cycle (meta-agent, blind judge, eval runs).
5. **Judge reliability.**
   - For the blind replay judge, measure agreement with a human label on a sample, and the order-swap flip rate.
6. **Reproducibility.**
   - Commit the seed dataset snapshot, suite, harness version documents and raw per-task outputs as JSON.
   - Pin model names and versions, temperatures and index settings, and record the date of each run.
   - Provide one command that regenerates the results table from the raw outputs.

## Limits of what's measured

- The numbers come from the author's own database and are not reproducible from the repo. There is no run log for the 29/29 suite.
- There is no baseline arm with self-improvement off, so the +38 pts average gain is not compared with a fixed or random-patch control.
- No confidence intervals are reported, and the number of cases behind each pass-rate row is small (the whole set is 84 graded cases), so single-case changes move the percentages a lot.
- The gains are measured on the same suite family the loop optimizes against, not on an independent frozen suite. Several roles show no change (Code Review, People, Risk).
- "0 leaks" is stated over the leak cases in the suite; the number of adversarial attempts is not given, so it is not a rate bound.
- First-time-right is a proxy built from user behaviour on 90 answers in a 10-person fictional org, with no cost or latency figures.

[Source repo](https://github.com/sandeepvijayarao09/omniq)
