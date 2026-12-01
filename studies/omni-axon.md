---
title: Omni-Axon routing evaluation
repo: https://github.com/sandeepvijayarao09/Omni-Axon
area: Agents
status: planned
question: Does Omni-Axon's Gemini router pick the right route (direct answer, saved workflow, new agent team) more often than always answering directly, and do the routed tasks finish successfully at a reasonable cost and latency?
headline: No measured evaluation yet; plan below.
---

# Omni-Axon routing evaluation

**What it is.** A chat app built at the Stanford x DeepMind hackathon (April 2026). Gemini classifies each message as `chat` (answer directly), `workflow` (run a saved agent pipeline) or `dynamic_task` (generate temporary agents), then the client runs the agents in order.

## Measured so far

The repo contains no routing-accuracy, task-success, cost or latency results. There is no eval, benchmark or results file. I checked the README, the file tree, the CI workflow and the tests.

What the repo does check, none of which is a model-quality measurement:

- **Unit tests with Gemini faked.** The README says the Vitest suite in `tests/` makes no network calls. [`tests/classification.test.ts`](https://github.com/sandeepvijayarao09/Omni-Axon/blob/main/tests/classification.test.ts) checks that `parseClassification` falls back to chat on invalid JSON, treats an unknown intent as chat, accepts a workflow only if its ID exists, and strips unimplemented tools from dynamic agents. This tests the parsing code, not whether Gemini picks the right route.
- **CI key-leak check.** [`ci.yml`](https://github.com/sandeepvijayarao09/Omni-Axon/blob/main/.github/workflows/ci.yml) runs type-check, tests and build. It then builds with a sentinel key and fails if the key appears in `dist/`. This is a security check, not an eval.
- **Stated limits (README).** Agents always receive the last six chat messages as context. The Drive tool lists the five most recent files and does not read their contents. Attachments are passed by file name only.

No pass rate, accuracy, latency or cost figure is stated anywhere in the repo, so none is reported here.

## Eval plan

This section is a plan. Nothing in it has been run.

**1. Routing accuracy vs baseline**
- Build a labelled request set with a fixed seed and a split: dev (used to tune the classifier prompt) and held-out test (touched once). Target n = 300 held-out requests, 100 per route, labelled by two people with disagreements resolved and Cohen's kappa reported.
- Include hard cases: requests that match a saved workflow only loosely, `@"Workflow Name"` forced calls, and multi-turn messages that depend on the last six messages.
- Baseline: always `chat`. Also report a keyword-rule baseline as a second reference point.
- Metrics: accuracy, per-route precision and recall, confusion matrix. Report accuracy with a Wilson 95% CI. Compare router and baseline on the same requests with McNemar's exact test. With three balanced routes the always-chat baseline should score near 33%, so the test set must reflect the real traffic mix; report both balanced and expected-mix accuracy.
- Run each request 5 times at the production temperature to measure route stability (share of requests with identical routes across runs).

**2. End-to-end task success**
- Fixed suite of 60 tasks (20 per route) with written pass criteria checked by a rubric plus a second grader on a 20% sample. Drive and Docs tasks run against a throwaway Google account.
- Compare three systems on the same tasks: full router, always-chat, and a hand-picked correct route (oracle routing). The gap between router and oracle isolates routing errors from agent errors.
- Success rate with Wilson 95% CIs; paired comparison with McNemar's test; effect size as a paired difference with a bootstrap 95% CI (10,000 resamples).

**3. Cost and latency per request**
- Log input and output tokens and wall-clock time for every Gemini call (classify, each agent step). Report median and p95 per route, with bootstrap 95% CIs, and cost per request from the published price on the run date.
- Report the overhead of classification alone vs the baseline's single call.

**4. Failure cases**
- Tag every failed run: wrong route, workflow ID not found (falls back to chat), dynamic agents with no tools or poor prompts, step output not usable as the next step's input, tool error, context lost beyond six messages.
- Publish the tag counts and 10 raw examples per major category.

**5. Reproducibility**
- Pin the Gemini model name and version, prompts, seed, and dataset hash. Commit the labelled set, run configs and raw per-request logs. One script (`npm run eval`) regenerates tables and CIs from the logs. Note that the Gemini API is not fully deterministic, so repeated runs are required and reported.

## Limits of what's measured

- Nothing about model behaviour is measured yet; status is `planned`.
- The unit tests use a faked Gemini, so a pass says the parser is correct, not that routing is correct.
- Passing CI shows the project builds and the key stays server-side.
- The planned numbers depend on a labelled set that does not exist yet. Labels are subjective for borderline requests, and n = 300 gives a Wilson interval of roughly plus or minus 5 points at 80% accuracy, so small differences will not be detectable.

[Source repo](https://github.com/sandeepvijayarao09/Omni-Axon)
