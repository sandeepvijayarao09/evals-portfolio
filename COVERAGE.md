# Evaluation coverage

Every system I've built and where its evaluation stands. "Full" means a study in `studies/` that meets [EVAL-STANDARD.md](EVAL-STANDARD.md); "partial" means a study exists but misses items on the checklist; "pending" means no study yet.

| System | Type | Status | Gap to close |
|---|---|---|---|
| [DeviceControlSlm](studies/devicecontrolslm.md) | On-device LM / agent | Full | |
| [RAG From Scratch](studies/rag-from-scratch.md) | Retrieval | Full | |
| [Dual LLM Router](studies/dual-llm-system.md) | Router / cascade | Full | answer quality, not only routing accuracy |
| [vllm-quant-bench](studies/vllm-quant-bench.md) | Inference efficiency | Full | |
| [closed-loop-bps](studies/closed-loop-bps.md) | BCI decoding | Full | |
| [falcon-stability](studies/falcon-stability.md) | BCI decoding | Full | |
| [NeuroRecursion](studies/neurorecursion.md) | BCI agents | Partial | gain not yet significant; more sessions |
| [spike-edge](studies/spike-edge.md) | Edge BCI | Full | |
| [Agent-Certifier](studies/agent-certifier.md) | Scanner | Partial | precision / recall on a labelled corpus |
| [Receipts](studies/receipts.md) | Code review agent | Partial | full run with blind tests |
| Anu (iOS / Android) | On-device agent | Pending | router eval exists in repo (60 cases); task-success suite, latency |
| Notova (iOS / Android) | On-device summarization | Pending | transcription WER, summary quality, latency |
| meeting-bot | Transcription | Pending | WER and speaker attribution accuracy |
| Autodoc | On-device vision logger | Pending | log accuracy vs hand labels |
| Omni-Axon | Orchestrator agent | Pending | routing and task success suite |
| omniq | Org assistant | Pending | task success, harness-improvement ablation |
| auren | Agent | Pending | task success suite |
| cellblock | Sandbox | Pending | escape-test pass rate, overhead |
| courier-queue | Job queue | Pending | throughput, delivery guarantees under faults |
| autofill-pro | Extension | Pending | field-fill accuracy across the 46 sites |
