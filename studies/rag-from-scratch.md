---
title: RAG From Scratch
repo: https://github.com/sandeepvijayarao09/rag-from-scratch
area: Retrieval
status: full
question: Which commonly recommended RAG techniques measurably improve retrieval on a labelled benchmark, once each is tested with paired statistics?
headline: A strong reranker (Qwen3-Reranker-4B) significantly improved nDCG@10 by +0.044 on dense retrieval and +0.110 on BM25, while LLM query rewriting significantly lowered it.
---

# RAG From Scratch

**Question.** Teams often add RAG techniques (chunking, fusion, reranking, query rewriting) by default. I implemented ten of them without frameworks and measured each on one benchmark to see which help, which hurt, and which make no detectable difference.

## Setup
- Benchmark: BEIR SciFact, 5,183 scientific abstracts and 300 labelled test queries. Metric is nDCG@10.
- Baseline: dense retrieval with `bge-base-en-v1.5` at 0.759, checked against a published figure of roughly 0.741 before building on it.
- Three embedding models: `bge-base-en-v1.5`, `embeddinggemma-300m`, `qwen3-embedding-4b`.
- Three rerankers: `bge-reranker-base`, `bge-reranker-v2-m3`, `Qwen3-Reranker-4B`.
- Query rewriting (HyDE, step-back, decomposition) used `gemma4:12b` at temperature 0.
- Anything tuned (fusion weights, blend weights) was tuned on the 809 SciFact train queries and scored once on test.
- Built from scratch in Python and NumPy: no LangChain, no LlamaIndex, no vector database.

## Results

Change in nDCG@10 on the same 300 queries, with bge-base as the embedder. Each row is a paired comparison.

| Technique | Delta nDCG@10 | 95% CI | Verdict |
|---|---|---|---|
| Rerank dense, Qwen3-Reranker-4B | +0.044 | [+0.019, +0.070] | better |
| Rerank BM25, Qwen3-Reranker-4B (vs BM25 alone) | +0.110 | [+0.082, +0.140] | better |
| Rerank BM25, bge-reranker-base (vs BM25 alone) | +0.041 | [+0.016, +0.067] | better |
| Query decomposition | -0.087 | [-0.120, -0.055] | worse |
| HyDE | -0.040 | [-0.069, -0.012] | worse |
| Step-back prompting | -0.039 | [-0.064, -0.015] | worse |
| Rerank dense, bge-reranker-base | -0.033 | [-0.062, -0.004] | no detectable difference after Holm |
| Weighted hybrid 0.7/0.3 | +0.010 | [-0.006, +0.027] | no detectable difference |
| Multi-query (3 paraphrases + RRF) | +0.009 | [-0.010, +0.028] | no detectable difference |
| Late interaction (ColBERT, full corpus) | +0.002 | [-0.027, +0.031] | no detectable difference |

Chunking (6 configs), RRF fusion (3 variants), the BGE query prefix and contextual retrieval also showed no detectable difference on bge-base.

- A strong reranker reliably helps. Qwen3-Reranker-4B lifts BM25 from 0.665 to 0.776, and on dense retrieval it improves 54 queries and worsens 12 (with a tuned blend). The smaller `bge-reranker-base` cannot improve a strong dense ranking, so the gain depends on the reranker being stronger than the first stage.
- LLM query rewriting is a finding about this corpus, not a defect in the study. It was significantly worse in 8 of 9 technique-by-embedder cases. SciFact claims are already the best query for their own evidence: a hypothetical answer invents details, a broader question retrieves background, and splitting an atomic claim loses it. Blending the rewrite back in with the original, tuned on train, only recovers a tie (+0.002 to +0.014, none significant).
- The embedding model matters more than any technique: `embeddinggemma-300m` alone scores 0.799, more than any technique adds on top of bge-base.
- The reranker has a cost. On one laptop (Apple Silicon, MPS) reranking 50 dense candidates took 14.6 s per query (p90 20.4 s) for Qwen3-Reranker-4B, against 17 ms for dense retrieval alone.

## Method: what makes this trustworthy
- Every result was re-tested with paired statistics: a bootstrap 95% confidence interval over per-query scores, Holm-corrected within each stage.
- The first version reported raw mean differences. The re-test reproduced its numbers almost exactly (same 0.759 baseline, same -0.033 reranker result, same +0.041 on BM25) and added significance tests, which narrowed the conclusions: chunking, RRF and the query prefix moved into the noise, and the three query-rewriting results were confirmed with a larger rewriter on all 300 queries. The full list of changes is in [v2/README.md](https://github.com/sandeepvijayarao09/rag-from-scratch/blob/main/v2/README.md).
- Three embedding models and three rerankers, so a result is not tied to one model. Per-model tables are in [results/v2/RESULTS.md](https://github.com/sandeepvijayarao09/rag-from-scratch/blob/main/results/v2/RESULTS.md).
- For techniques that failed, a "repaired" variant was tried, with settings chosen on the train split only.
- Cheap diagnostics ran before expensive experiments. Only nine of 300 queries are found by BM25 and missed by dense, and only 2.8% of abstracts exceed bge-base's 512-token window, which predicted the fusion and chunking nulls.
- Unit tests cover the pure-Python core (metrics, BM25, fusion, chunking) and need no Ollama or data. Per-query scores are kept in `results/v2/`.

## Limits
- One corpus. SciFact abstracts are short and single-topic, close to the best case for dense retrieval and close to the worst case for chunking and query rewriting. Several results may flip on long multi-topic documents; this was not tested.
- n=300. Paired tests on 300 queries detect differences of roughly 0.02 to 0.03 nDCG, so "no detectable difference" means smaller than that, not zero.
- The expensive stages use subsets: contextual retrieval runs on a 600-document subset, and the generation and self-correction stages on 16 to 30 sampled queries, so those results are directional.
- Stages 13 to 15 (multi-hop retrieval, GraphRAG, production scale) are roadmap notes with no results.

## Reproduce
From the repo's own documentation (needs [Ollama](https://ollama.com)):

```bash
ollama pull hf.co/CompendiumLabs/bge-base-en-v1.5-gguf
ollama pull gemma4:e4b
pip install -r requirements.txt
./scripts/download_data.sh
./scripts/reproduce.sh              # headline baselines, a few minutes cold
pip install -r requirements-dev.txt && pytest
./v2/run_all.sh fast && python v2/report.py   # re-run the tested comparisons
```

The full v2 re-run takes about a day on a laptop, most of it 12B generation; `fast` skips the LLM stages. Setup details are in the [README](https://github.com/sandeepvijayarao09/rag-from-scratch/blob/main/README.md).

[Source repo](https://github.com/sandeepvijayarao09/rag-from-scratch)
