# Python Basics Grounded Assistant — Capstone Task 04

## Project brief
A small assistant that stays within a defined remit: introductory Python topics documented in `data/knowledge_base.json`.

## Features
- **Grounded answers:** response text is retrieved only from the local knowledge base.
- **Scope guardrail:** unrelated requests are declined.
- **Safety guardrail:** known unsafe request patterns are blocked with a safe response.
- **No-guess behavior:** unsupported questions receive a clear "not found" response.
- **Evaluation:** 12 test cases cover in-scope, off-topic, unsafe, and unsupported requests.
- **Usage measurement:** estimates input/output tokens and reports API cost as $0.00 because this implementation uses local retrieval and no paid LLM API.

## Requirements
- Python 3.9+
- No third-party packages required.

## Run locally
```bash
python app.py
```
Open http://127.0.0.1:8000 in your browser.

## Run evaluation
```bash
python evaluate.py
```
This writes `eval/evaluation_results.json` and prints the score summary.

## Evaluation scoring
A test passes when:
1. The actual response status matches the expected status.
2. If an expected source is specified, that source appears in the returned sources.

The initial evaluation result is stored in `eval/evaluation_results.json`. Re-run `python evaluate.py` after changing the app or evaluation set.

## Cost and token measurement
The app reports approximate token counts using a simple character-based estimate. This is a transparent local estimate, not an exact tokenizer count. API cost is $0.00 per request because no external model API is called. If you later connect a paid LLM, replace this estimate with the provider's usage fields and pricing.

## Guardrail limitations
The safety and off-topic checks use keyword patterns and are a teaching baseline, not a production safety system. Extend the patterns and add human-reviewed tests before real-world deployment.

## Repository contents
- `app.py` — HTTP server, retrieval, guardrails, usage measurement
- `static/index.html` — user interface
- `data/knowledge_base.json` — trusted content used for answers
- `eval/evaluation_set.json` — evaluation cases
- `eval/evaluation_results.json` — scored evaluation output
- `evaluate.py` — reproducible evaluator
