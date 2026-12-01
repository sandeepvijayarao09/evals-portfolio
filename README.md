# Evals portfolio: Sandeep Vijayarao

Evaluations of the AI systems I build: what each one was tested on, what the numbers say, and how far to trust them.

Every number on these pages is copied from the source repo it links to; nothing is re-estimated here. Null and negative results are reported alongside the wins, because knowing what doesn't help is part of the result. CI checks every measured number against its source repo on each push.

Every system I build gets a study: **Full** when it has a held-out evaluation with a baseline and uncertainty, **Partial** when some of that is missing, and **Planned** when only the eval plan exists. Numbers inside an eval plan are targets, not results.

## Studies

<!-- studies:start -->
| Status | Area | Study | Question | Headline |
|---|---|---|---|---|
| Full | On-device LMs | [DeviceControlSlm](studies/devicecontrolslm.md) | Does a ~4.1M-parameter from-scratch model beat a LoRA-fine-tuned Qwen2.5-0.5B at turning device-control requests into correct device actions, on familiar and on new phrasing? | On familiar phrasing the from-scratch model wins, 67.2% vs 51.6% (43 vs 33 of 64, McNemar p = 0.013), but on new phrasing it is a tie, 32.7% vs 36.4% (18 vs 20 of 55, p = 0.82). |
| Full | Retrieval | [RAG From Scratch](studies/rag-from-scratch.md) | Which commonly recommended RAG techniques measurably improve retrieval on a labelled benchmark, once each is tested with paired statistics? | A strong reranker (Qwen3-Reranker-4B) significantly improved nDCG@10 by +0.044 on dense retrieval and +0.110 on BM25, while LLM query rewriting significantly lowered it. |
| Full | Routing | [Dual LLM System: cascade router ablation](studies/dual-llm-system.md) | Does a cascade router that picks a small or large model per query beat a one-line word-count rule, and where does its gain come from? | The full cascade routes 95.8% of 1,000 labelled queries correctly (95% CI 94.6–97.0) against 89.7% for a one-line word-count rule, but the ML router's own gain traces to query length, a quirk of the benchmark labels, and these are routing accuracies, not answer quality. |
| Full | Inference efficiency | [vllm-quant-bench: what quantization buys and costs in vLLM](studies/vllm-quant-bench.md) | How much faster does each weight quantization format make Qwen2.5-1.5B-Instruct in vLLM, at which batch sizes, and what does it cost in GSM8K accuracy? | MLX INT4 is 2.66x faster than BF16 at batch 1 but loses 5.2 GSM8K points (p < 0.001); at batch 64 every quantized format is 19-33% slower than BF16, and both INT8 formats stay within noise on accuracy. |
| Full | BCI decoding | [Closed-loop BPS harness](studies/closed-loop-bps.md) | Does offline decoding accuracy predict closed-loop cursor control in a brain-computer interface (BCI) simulation? | Offline R² did not rank closed-loop bits per second (BPS): GRUs had the best R² (0.845–0.881) but scored 0.47–0.79 BPS, while a lag-augmented Kalman filter (R² 0.553) scored best at 3.07 BPS against a 9.24 BPS simulator ceiling. |
| Full | BCI decoding | [Label-free adaptation for intracortical BCI decoders on FALCON](studies/falcon-stability.md) | Can label-free adaptation replace labelled recalibration of an intracortical brain-computer interface (BCI) decoder across days? | No: on pooled M1 (7 held-out days), per-day input normalisation lifts a frozen Wiener filter from R² −1.779 to +0.363, about a minute of labels adds +0.030 [+0.019, +0.042], and no explicit label-free alignment method beat its unaligned parent. |
| Full | BCI decoding | [spike-edge: spike detection under implant-like limits](studies/spike-edge.md) | Does a tiny int8 classifier on a gated, integer-only front-end detect real spikes better than a tuned threshold, at implant-like compute and bandwidth? | On 20 real paired ground-truth cells with frozen models, gated int8 MLP-8 beat the tuned threshold on 16/20 cells (mean Δrecall +0.025 [+0.013, +0.038], p = 0.001), but against a per-electrode oracle threshold the gain shrinks to +0.008 [−0.001, +0.017]. |
| Partial | Inference efficiency | [Wearable AI Build Day: EMG gesture model speed vs accuracy](studies/wearable-ai-build-day.md) | How much faster and smaller can Meta's wrist-EMG gesture model get on a named CPU before its mean CLER on held-out test users rises by more than a set tolerance? | Meta's pretrained baseline scores a mean CLER of 0.1819 on all 10 test users, and INT8 LSTM + Linear is 2.3× faster on Colab (0.0791 vs 0.0745 quick CLER) but 8× slower on a MacBook M5 Pro. |
| Partial | BCI decoding | [NeuroRecursion](studies/neurorecursion.md) | Can label-free agents keep a frozen brain-computer interface (BCI) decoder usable from day to day without the user recalibrating it? | On FALCON H1 the agents beat the frozen decoder on 6 of 7 days (mean velocity R² -0.016 vs -0.062), but the paired gain of +0.047 (95% CI -0.073 to +0.125) is not statistically significant. |
| Partial | Agents | [Anu on-device agent](studies/anu.md) | Does Anu's router and agent loop pick the right model tier and complete tool tasks safely on a phone, at what latency, memory and battery cost? | On the Android sibling, the router puts 33 of 40 (83%) held-out requests on the right tier; the iOS task classifier scores 91.7% (55 of 60) on a 60-case eval. |
| Partial | Agents | [Auren agent task suite](studies/auren.md) | Does the Muse agent complete cross-app commands correctly and within the safety tiers, and how does it compare with a baseline? | Live on Muse Wonder, 18 of 20 eval cases pass with 0 tier violations and p50 7.2 s end to end (single run, no baseline). |
| Partial | Agents | [omniq self-improving harness](studies/omniq.md) | Does omniq's self-improving harness raise task success over a fixed baseline without leaking documents a user may not see? | 26 automatic playbook decisions: 6 kept at +38 pts average gain, 12 undone, 4 refused, 0 leaks in kept versions (author-run, no baseline or CIs). |
| Partial | Agent safety | [Agent Certifier](studies/agent-certifier.md) | How much can a purely static scanner tell you about the security and quality of AI agent code, and how is that scanner itself tested? | The scanner runs 60 checks across six categories and is covered by 25 backend tests in CI, but it reports no measured precision or recall. |
| Partial | Agent safety | [cellblock sandbox evaluation](studies/cellblock.md) | Does cellblock contain escape attempts and enforce resource limits at a start-up cost close to a plain process and Docker? | Cold start, launch to first user instruction, is p50 0.86 ms and p99 1.24 ms over 1,000 runs, and 19 escape tests pass on aarch64 and x86_64 CI. |
| Partial | Code review agents | [Receipts, verifying AI-written pull requests](studies/receipts.md) | Can an independent verifier catch AI-written pull requests that fake "tests pass" without blocking honest ones? | With no model calls (static and mutation checks only), Receipts caught 7 of 12 bad PRs and blocked 0 of 6 honest PRs; the full run with blind tests is still pending. |
| Partial | Apps | [Autodoc on-device work log](studies/autodoc.md) | How accurately does Autodoc attribute screen activity to the right project and summarise it faithfully, at what CPU, memory and battery cost, while keeping all data on the device? | 126 unit tests pass via swift test and inference is roughly 10-20 s per capture on an M-series Mac, but no attribution accuracy has been measured yet. |
| Partial | Apps | [AutoFill Pro field-matching evaluation](studies/autofill-pro.md) | How accurately does AutoFill Pro fill the right value into each field of real job-application forms, compared with Chrome's built-in autofill? | The test suite has 1300 field-matching cases, with patterns tested against field labels from 46 job sites and applicant-tracking systems; no baseline or fill-accuracy rate is measured yet. |
| Partial | Apps | [Meeting Bot transcription speed and accuracy](studies/meeting-bot.md) | How fast and how accurate is on-device Whisper transcription, with Me/Them speaker labels, on real meeting audio compared with a baseline? | On a 13.7 s synthesized clip on an M-series Mac, large-v3-turbo ran 29x faster than real time (README); no word error rate, diarization or summary-quality result is published. |
| Partial | Systems | [Courier Queue durability and throughput](studies/courier-queue.md) | How much throughput does Courier keep when every job is made durable, and does it lose or duplicate jobs under crashes and partitions, compared with an established queue? | Write-ahead log with fsync every 256 records reached 26.7-28.1 K jobs/sec on an Apple M5 Pro laptop, against 152-162 jobs/sec with fsync on every record (no baseline queue compared). |
| Planned | Agents | [Omni-Axon routing evaluation](studies/omni-axon.md) | Does Omni-Axon's Gemini router pick the right route (direct answer, saved workflow, new agent team) more often than always answering directly, and do the routed tasks finish successfully at a reasonable cost and latency? | No measured evaluation yet; plan below. |
| Planned | Apps | [Notova on-device transcription and summaries](studies/notova.md) | How accurate, how good, and how fast and power-hungry are Notova's on-device transcripts and summaries compared with simple baselines? | No measured evaluation yet; plan below. |
| Planned | Apps | [Tryon-AiStudio size and measurement accuracy](studies/tryon.md) | How close are the photo-derived chest, waist and hip measurements to a tape measure, and does the recommended size agree with a real fitted size more often than a chart lookup from self-reported measurements? | No measured evaluation yet; plan below. |
<!-- studies:end -->

## How these are evaluated

The bar each study is held to, and the template every new system gets, are in [EVAL-STANDARD.md](EVAL-STANDARD.md). Which systems have a full evaluation, which are partial, and which repos have no study yet is tracked in [COVERAGE.md](COVERAGE.md). It is regenerated from the live repo list, so a new repo shows up there automatically.

## Layout

```
studies/           one study per system: what's measured, method, limits, and the eval plan
EVAL-STANDARD.md   the evaluation checklist and metrics per system type
COVERAGE.md        generated: every system, its status, and repos with no study yet
templates/         blank study file to copy for a new system
tools/             verify_numbers.py (every number must exist in its source repo),
                   build_index.py (regenerates the table below and COVERAGE.md)
.github/workflows/ CI on every push; weekly job that opens an issue for new uncovered repos
```

Main profile: [@sandeepvijayarao09](https://github.com/sandeepvijayarao09) · [sandeepvijayarao.com](https://sandeepvijayarao.com)
