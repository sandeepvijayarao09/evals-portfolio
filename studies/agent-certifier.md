---
title: Agent Certifier
repo: https://github.com/sandeepvijayarao09/Agent-Certifier
area: Agent safety
status: partial
question: How much can a purely static scanner tell you about the security and quality of AI agent code, and how is that scanner itself tested?
headline: The scanner runs 60 checks across six categories and is covered by 25 backend tests in CI, but it reports no measured precision or recall.
---

# Agent Certifier

**Question.** Agent Certifier scans the source of an AI agent and returns a weighted score and a certification tier. How is that scanner tested, and what does the repo actually show about its accuracy?

## Setup
- Input: a single agent file (`.py .js .ts .go .java .rb .rs .cpp .cc .cs .php .json`). The code is never executed; analysis is regex patterns and heuristics.
- 60 checks in six categories (Security, Stability, Performance, Informatics, Compliance, Ethics), 10 checks per category.
- Scoring: each check returns 0 to 100 and a status (pass, warning, fail). Category score is the mean of its 10 checks. Overall weights: Security 30%, Stability 20%, Performance 15%, Informatics 15%, Compliance 10%, Ethics 10%.
- Tiers: PLATINUM (90+), GOLD (80+), SILVER (70+), BRONZE (60+), NOT_CERTIFIED (below 60).
- Each check maps to controls in 8 frameworks, including OWASP Agentic Top 10 (2026), OWASP LLM Top 10 (2025), CWE, GDPR, ISO/IEC 42001 and NIST AI RMF.
- A separate agentic governance lane flags agent-specific risks (shell-out tools, wildcard scopes, unguarded delegation, non-TLS endpoints). It is advisory and does not change the weighted score.
- Evaluation inputs: four sample files in [`examples/`](https://github.com/sandeepvijayarao09/Agent-Certifier/tree/main/examples).

## Results
The README reports results from a local run on the four sample files:

| Sample file | What it contains | Score | Tier |
|---|---|---|---|
| `hardened_agent.py` | Input sanitization, timeouts, PII redaction, human escalation | 78.9 | SILVER |
| `agent_card.json` | A2A Agent Card with a non-TLS URL and no security scheme | 66.9 | BRONZE |
| `mcp_ops_agent.py` | Shell-out MCP tool, wildcard scope, delegation, `http://` tool server | 65.3 | BRONZE |
| `insecure_support_agent.py` | Hardcoded credential, prompt injection, `exec`/`eval`, shell and SQL injection, `pickle` | 57.7 | NOT_CERTIFIED |

- The ordering matches intent: the hardened sample scores highest and the deliberately insecure sample is the only one below 60.
- `mcp_ops_agent.py` produced 6 agentic findings, and the Agent Card also produced agentic findings. These do not move the core score because that lane is advisory.
- The Agent Card landing in BRONZE shows a known weakness: checks that reward good practice give short or non-code files a middle score rather than zero.
- These are four hand-picked samples, not a labelled corpus, so they illustrate behaviour but do not measure accuracy.

## Method: what makes this trustworthy
- 25 pytest tests cover the API flow, hardening, orchestrator, standards mapping and the agentic lane (test files: `test_api_flow.py`, `test_hardening.py`, `test_orchestrator.py`, `test_standards.py`, `test_agentic.py`).
- CI on GitHub Actions runs pytest plus the frontend typecheck and production build on every push to `main` and on pull requests.
- Analyzers run in separate processes that are hard-killed on timeout, so a bad input cannot hang a scan.
- Upload validation, size limits and per-client rate limits are in place.
- The per-check mapping to framework controls is in one file, [`standards.py`](https://github.com/sandeepvijayarao09/Agent-Certifier/blob/main/backend/app/services/analyzer/standards.py), so it can be reviewed. A control's status is the most severe result among the checks mapped to it.
- The README states its own limits: pattern matching, not program analysis, with false positives and false negatives expected.

## Limits
- No measured precision or recall yet. There is no labelled corpus and no false-positive or false-negative rate in the repo.
- The tests check that the service works (API, limits, timeouts, mapping, agentic lane). The README does not say they check detection accuracy per check.
- Regex matching can flag a string that looks like a secret (false positive) and miss an injection the patterns do not recognise (false negative), per the README.
- A tier is a signal for review, not an audit or a compliance attestation.

## Reproduce
The README documents these commands.

Backend tests:

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

Frontend typecheck and build:

```bash
cd frontend
npm ci
npx tsc --noEmit && npm run build
```

Scan a sample through the API (after `docker-compose up --build`):

```bash
ID=$(curl -s -F "file=@examples/insecure_support_agent.py" localhost:8000/api/agents/upload | python -c "import sys,json;print(json.load(sys.stdin)['id'])")
curl -s -X POST localhost:8000/api/agents/$ID/run
curl -s localhost:8000/api/agents/$ID/report
```

Details: [README](https://github.com/sandeepvijayarao09/Agent-Certifier/blob/main/README.md).

[Source repo](https://github.com/sandeepvijayarao09/Agent-Certifier)
