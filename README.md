# Evals portfolio: Sandeep Vijayarao

Evaluations of the AI systems I build: what each one was tested on, what the numbers say, and how far to trust them.

Every number on these pages is copied from the source repo it links to; nothing is re-estimated here. Null and negative results are reported alongside the wins, because knowing what doesn't help is part of the result.

## Studies

| Area | Study | Question | Headline | Source |
|---|---|---|---|---|
| On-device LMs | [DeviceControlSlm](studies/devicecontrolslm.md) | Does a ~4.1M-parameter from-scratch model beat a LoRA-fine-tuned Qwen2.5-0.5B at turning device-control requests into correct device actions, on familiar and on new phrasing? | On familiar phrasing the from-scratch model wins, 67.2% vs 51.6% (43 vs 33 of 64, McNemar p = 0.013), but on new phrasing it is a tie, 32.7% vs 36.4% (18 vs 20 of 55, p = 0.82). | [repo](https://github.com/sandeepvijayarao09/DeviceControlSlm) |
| Retrieval | [RAG From Scratch](studies/rag-from-scratch.md) | Which commonly recommended RAG techniques measurably improve retrieval on a labelled benchmark, once each is tested with paired statistics? | A strong reranker (Qwen3-Reranker-4B) significantly improved nDCG@10 by +0.044 on dense retrieval and +0.110 on BM25, while LLM query rewriting significantly lowered it. | [repo](https://github.com/sandeepvijayarao09/rag-from-scratch) |
| Routing | [Dual LLM System: cascade router ablation](studies/dual-llm-system.md) | Does a cascade router that picks a small or large model per query beat a one-line word-count rule, and where does its gain come from? | The full cascade routes 95.8% of 1,000 labelled queries correctly (95% CI 94.6–97.0) against 89.7% for a one-line word-count rule, but the ML router's own gain traces to query length, a quirk of the benchmark labels, and these are routing accuracies, not answer quality. | [repo](https://github.com/sandeepvijayarao09/dual-llm-system) |
| Inference efficiency | [vllm-quant-bench: what quantization buys and costs in vLLM](studies/vllm-quant-bench.md) | How much faster does each weight quantization format make Qwen2.5-1.5B-Instruct in vLLM, at which batch sizes, and what does it cost in GSM8K accuracy? | MLX INT4 is 2.66x faster than BF16 at batch 1 but loses 5.2 GSM8K points (p < 0.001); at batch 64 every quantized format is 19-33% slower than BF16, and both INT8 formats stay within noise on accuracy. | [repo](https://github.com/sandeepvijayarao09/vllm-quant-bench) |
| BCI decoding | [Closed-loop BPS harness](studies/closed-loop-bps.md) | Does offline decoding accuracy predict closed-loop cursor control in a brain-computer interface (BCI) simulation? | Offline R² did not rank closed-loop bits per second (BPS): GRUs had the best R² (0.845–0.881) but scored 0.47–0.79 BPS, while a lag-augmented Kalman filter (R² 0.553) scored best at 3.07 BPS against a 9.24 BPS simulator ceiling. | [repo](https://github.com/sandeepvijayarao09/closed-loop-bps) |
| BCI decoding | [Label-free adaptation for intracortical BCI decoders on FALCON](studies/falcon-stability.md) | Can label-free adaptation replace labelled recalibration of an intracortical brain-computer interface (BCI) decoder across days? | No: on pooled M1 (7 held-out days), per-day input normalisation lifts a frozen Wiener filter from R² −1.779 to +0.363, about a minute of labels adds +0.030 [+0.019, +0.042], and no explicit label-free alignment method beat its unaligned parent. | [repo](https://github.com/sandeepvijayarao09/falcon-stability) |
| BCI decoding | [NeuroRecursion](studies/neurorecursion.md) | Can label-free agents keep a frozen brain-computer interface (BCI) decoder usable from day to day without the user recalibrating it? | On FALCON H1 the agents beat the frozen decoder on 6 of 7 days (mean velocity R² -0.016 vs -0.062), but the paired gain of +0.047 (95% CI -0.073 to +0.125) is not statistically significant. | [repo](https://github.com/sandeepvijayarao09/neurorecursion) |
| BCI decoding | [spike-edge: spike detection under implant-like limits](studies/spike-edge.md) | Does a tiny int8 classifier on a gated, integer-only front-end detect real spikes better than a tuned threshold, at implant-like compute and bandwidth? | On 20 real paired ground-truth cells with frozen models, gated int8 MLP-8 beat the tuned threshold on 16/20 cells (mean Δrecall +0.025 [+0.013, +0.038], p = 0.001), but against a per-electrode oracle threshold the gain shrinks to +0.008 [−0.001, +0.017]. | [repo](https://github.com/sandeepvijayarao09/spike-edge) |
| Agent safety | [Agent Certifier](studies/agent-certifier.md) | How much can a purely static scanner tell you about the security and quality of AI agent code, and how is that scanner itself tested? | The scanner runs 60 checks across six categories and is covered by 25 backend tests in CI, but it reports no measured precision or recall. | [repo](https://github.com/sandeepvijayarao09/Agent-Certifier) |
| Code review agents | [Receipts, verifying AI-written pull requests](studies/receipts.md) | Can an independent verifier catch AI-written pull requests that fake "tests pass" without blocking honest ones? | With no model calls (static and mutation checks only), Receipts caught 7 of 12 bad PRs and blocked 0 of 6 honest PRs; the full run with blind tests is still pending. | [repo](https://github.com/sandeepvijayarao09/receipts) |

## How these are evaluated

The bar each study is held to, and the template every new system gets, are in [EVAL-STANDARD.md](EVAL-STANDARD.md). Which systems have a full evaluation and which are still pending is tracked in [COVERAGE.md](COVERAGE.md).

## Layout

```
studies/           one case study per system: question, setup, results, method, limits, reproduce
EVAL-STANDARD.md   the evaluation checklist and the template for new systems
COVERAGE.md        every system I've built and the status of its evaluation
templates/         blank study file to copy for a new system
```

Main profile: [@sandeepvijayarao09](https://github.com/sandeepvijayarao09) · [sandeepvijayarao.com](https://sandeepvijayarao.com)
