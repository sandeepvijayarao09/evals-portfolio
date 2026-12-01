# Evaluation standard

Every agent or AI system I build gets a study in `studies/` before I call it done. This is the bar.

## Checklist

1. **A question, not a demo.** One sentence ending in "?", answerable with a number.
2. **A baseline that could win.** The simplest reasonable alternative (a rule, a smaller model, the untuned default), run on the same data.
3. **Held-out data.** Test data never used for tuning, prompts or thresholds. For language models: a contamination check between train and test.
4. **Enough samples, stated.** Report n. Prefer paired comparisons on the same items.
5. **Uncertainty.** 95% confidence intervals (bootstrap is fine); a paired test (McNemar, paired bootstrap, Wilcoxon) for every "A beats B" claim; multiple-comparison correction when testing many variants.
6. **Ablations.** Remove each part that is claimed to matter and measure the drop.
7. **The cost side.** Latency, memory, tokens or dollars next to every quality number.
8. **Safety and failure cases.** For agents: unsafe-action rate, refusal/over-refusal, and the worst failures, read by hand.
9. **Reproducible.** Seeds, pinned environment, one command that regenerates every table and figure from committed results.
10. **Limits written down.** What the result does not show.

## Agent-specific metrics

| System type | Measure |
|---|---|
| Router / cascade | routing accuracy vs a trivial rule, cost per query, deferral curve |
| Tool-using agent | task success on a fixed suite, tool-call validity, unsafe-execution rate, steps per task |
| RAG / retrieval | nDCG@10 or recall@k on a public benchmark, answer accuracy measured separately |
| On-device model | accuracy plus latency, memory and battery on named hardware |
| Code / review agent | catch rate on seeded bad changes, false-block rate on honest changes |
| Classifier / scanner | precision and recall on a labelled corpus, including clean code |

## Status levels

- **Full**: checklist items 1–5 and 9 are met in the source repo.
- **Partial**: real measurements exist, but some of 1–5 or 9 are missing; the study's eval plan says which.
- **Planned**: nothing measured yet; the study holds the eval plan.

## For each new system

New public repos show up automatically: the weekly workflow regenerates `COVERAGE.md` and keeps one open issue listing every repo with no study.

1. Copy `templates/study.md` to `studies/<repo-name>.md` and fill it from the system's own repo. Measured numbers must appear in that repo verbatim.
2. Run the checks locally:
   ```bash
   python tools/verify_numbers.py   # every number in a study exists in its source repo
   python tools/build_index.py      # regenerates the README table and COVERAGE.md
   ```
3. Push. CI runs both checks and fails if a number can't be found or the index is stale.
4. When the eval plan is run, move its results into "Measured so far" in the source repo first, then here, and raise the status.

Repos that aren't systems (profile, sites, fixtures) go in `tools/not-systems.txt` with a reason.
