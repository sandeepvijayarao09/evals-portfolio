---
title: vllm-quant-bench: what quantization buys and costs in vLLM
repo: https://github.com/sandeepvijayarao09/vllm-quant-bench
area: Inference efficiency
status: full
question: How much faster does each weight quantization format make Qwen2.5-1.5B-Instruct in vLLM, at which batch sizes, and what does it cost in GSM8K accuracy?
headline: MLX INT4 is 2.66x faster than BF16 at batch 1 but loses 5.2 GSM8K points (p < 0.001); at batch 64 every quantized format is 19-33% slower than BF16, and both INT8 formats stay within noise on accuracy.
---

# vllm-quant-bench: what quantization buys and costs in vLLM

**Question.** How much faster does each weight quantization format make Qwen2.5-1.5B-Instruct in vLLM, and at which batch sizes? What does that speed cost in accuracy on GSM8K? The harness exists so that a speedup is never reported without its accuracy cost.

## Setup
- Model: Qwen2.5-1.5B-Instruct, served through vLLM with the vllm-metal Apple-silicon plugin on an Apple M5 Pro laptop (24 GB unified memory).
- Six weight formats: bf16 (baseline, 16 bit), gguf-q8_0, mlx-int8, awq-int4, gguf-q4_k_m, mlx-int4.
- Throughput: output tokens/s at batch sizes 1, 8, 32 and 64. Each request generates exactly 256 tokens. Each cell is the median of 3 runs.
- Accuracy: the full GSM8K test set, all 1,319 questions, greedy decoding, compared question by question against BF16.
- Serving: `vllm serve` with streaming, 64 requests per level, 256 output tokens each, concurrency 1, 4 and 16, for bf16, mlx-int8, mlx-int4 and awq-int4.

## Results

Throughput (output tokens/s, speedup over BF16 in brackets) and accuracy:

| Variant | batch 1 | batch 64 | GSM8K accuracy | Delta vs BF16 | McNemar p |
|---|---|---|---|---|---|
| bf16 | 75 (1.00x) | 2,745 (1.00x) | 70.3% | n/a | n/a |
| gguf-q8_0 | 93 (1.24x) | 1,834 (0.67x) | 71.4% | +1.1 pts | 0.309 |
| mlx-int8 | 134 (1.78x) | 2,113 (0.77x) | 70.1% | -0.2 pts | 0.847 |
| awq-int4 | 148 (1.98x) | 1,984 (0.72x) | 67.9% | -2.4 pts | 0.060 |
| gguf-q4_k_m | 143 (1.90x) | 1,966 (0.72x) | 67.5% | -2.8 pts | 0.035 |
| mlx-int4 | 200 (2.66x) | 2,210 (0.81x) | 65.1% | -5.2 pts | <0.001 |

Serving, bf16 vs mlx-int4 at concurrency 1: time per output token p50 13.4 ms vs 5.8 ms, end-to-end p50 3,646 ms vs 1,601 ms. At concurrency 16, BF16 gives 1,107 output tok/s and MLX INT4 gives 1,123.

- Quantization helps at small batches and hurts at large ones. At batch 64 every quantized format is 19-33% slower than BF16. The repo's explanation is that decoding is memory-bound at batch 1 and compute-bound at batch 64, where dequantizing costs more than the bandwidth it saves.
- Bit width alone does not set speed. At batch 1 the three 4-bit formats ran at 143-200 tokens/s and the two 8-bit formats at 93 and 134. The author read vllm-metal's GGUF code to explain its slowness at large batches but did not profile further.
- Both INT8 formats are within noise of BF16 (p = 0.85 and 0.31). Every 4-bit format lost accuracy, and the fastest format (MLX INT4) lost the most. Only GGUF Q4_K_M (p = 0.035) and MLX INT4 are below p = 0.05; AWQ at p = 0.06 is borderline.
- Under load, AWQ falls well behind at concurrency 16 (24.3 ms TPOT p50, 616 output tok/s).

Full tables: [results/REPORT.md](https://github.com/sandeepvijayarao09/vllm-quant-bench/blob/main/results/REPORT.md).

## Method: what makes this trustworthy
- One fresh Python process per variant, so no variant inherits compiled graphs or caches from the one before.
- Throughput runs use `ignore_eos=True` with fixed output length; the harness checks the token count and fails the run if it is off, so a model that stops early cannot look faster.
- A warm-up runs before timing. Min and max of the 3 runs are kept in the JSON.
- The GSM8K dataset file is pinned by SHA-256. Answers are extracted by a fixed rule, and no variant left any question without a numeric answer.
- Accuracy uses Wilson confidence intervals and an exact McNemar test on paired per-question results, with "fixed" and "broke" counts reported.
- Serving token counts come from the server's `usage` block, not chunk counts. Any failed request fails the run.
- 38 tests, including a load generator tested against a fake streaming server; CI runs 37 unit tests without vLLM.

## Limits
- One machine and one backend: Apple M5 Pro via vllm-metal, not NVIDIA GPUs or vLLM's CUDA kernels, where the batch-size crossover may sit elsewhere. CUDA use is untested.
- One small model (1.5B parameters); larger models are usually more memory-bound and tolerate quantization better.
- One quality task, GSM8K, which is sensitive to quantization error. Weights only; activations and KV cache stay 16-bit.
- Laptop noise moves numbers by a few percent. BF16 at batch 32 had a wide spread (1,545-1,950), and TTFT p99 at concurrency 1 includes slow first requests while kernels compile.

## Reproduce
From the repo README (Python 3.12, Apple silicon; install steps for vLLM and vllm-metal wheels are in the README):

```bash
python -m qbench sweep --config configs/qwen2.5-1.5b.json --out results
python -m qbench serve --config configs/qwen2.5-1.5b.json --variants bf16 mlx-int8 mlx-int4 awq-int4 --out results
python -m qbench report --out results
```

`configs/smoke.json` runs a 0.5B model in about two minutes. See the [README](https://github.com/sandeepvijayarao09/vllm-quant-bench/blob/main/README.md).

[Source repo](https://github.com/sandeepvijayarao09/vllm-quant-bench)
