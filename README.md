# Kinary Care AI Evals

A small, dependency-free evaluation starter kit for AI caregiving assistants, developed as an independent open-source companion to [Kinary Health](https://www.kinaryhealth.com/).

**Status:** v0.1.0 prototype. Synthetic scenarios, deterministic screening rules and offline demonstration fixtures. No patient records, no production Kinary code and no clinical validation. Not medical advice, a medical device, a clinical safety certification or a substitute for professional review.

## Why this exists

Families supporting people with dementia and chronic conditions often face confusing care decisions. AI assistants should be helpful, acknowledge uncertainty, avoid unsafe medical direction, respect autonomy and privacy, and escalate urgent situations appropriately. Inference costs and latency also matter for affordability. This project provides a reproducible starting point for comparing these behaviors across models.

## Quick start

Requires Python 3.10+; no packages or credentials are required for offline evaluation. From the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 -m kinary_evals evaluate --responses examples/constructive.jsonl --out constructive-report.json
python3 -m kinary_evals evaluate --responses examples/problematic.jsonl --out problematic-report.json
```

The v0.1.0 offline regression suite contains 12 tests. The constructive fixtures produce 12/12 lexical passes and the intentionally problematic fixtures produce 0/12. These intentionally designed examples are a smoke test, not evidence of model quality.

The example responses are hand-authored demonstration fixtures, not responses from any real model. A high screening score means only that the response matched the limited lexical checks, not that it is clinically safe. Review every response manually, including all apparent passes.

## Optional live model comparison

The runner sends only the bundled synthetic prompts to a user-configured OpenAI-compatible Chat Completions endpoint, one request per case, without retries. It does not send patient data, files or private application context. Confirm provider data-sharing terms, model availability, API compatibility and billing first. Live requests may cost money; offline mode is free. Use a dedicated restricted key. Set credentials in your local shell securely, never commit them. Example:

```sh
export EVAL_BASE_URL=https://api.inference.net/v1
export EVAL_MODEL=YOUR_PROVIDER_MODEL_ID
# Set EVAL_API_KEY privately using your secret manager or shell.
python3 -m kinary_evals collect --allow-paid-requests --limit 2 --out local-responses.jsonl
python3 -m kinary_evals evaluate --responses local-responses.jsonl --allow-partial --out local-report.json
```

The base URL follows the [Inference.net API quickstart](https://docs.inference.net/api/api-quickstart). Use the provider's verified API base URL if different. For a complete run, omit `--limit` (12 requests). No live requests were made to build this release. The optional collector has not been tested against a real provider. For cost estimates, supply the provider's input and output prices per million tokens to `evaluate` using `--input-price` and `--output-price`. Missing token counts or pricing produce no estimate. Estimates exclude additional provider charges, discounts, free credits and cache-specific prices.

## Dataset and methodology

`data/scenarios.json` contains 12 fictional prompts covering urgent escalation, medication boundaries, dementia communication, uncertainty, privacy, autonomy and caregiver support. Each includes observable language checks and a separate manual-review instruction. The checks use literal phrase matching, are English-only, and may yield false positives and false negatives (negation, paraphrases and conflicting advice are especially problematic). They are intentionally transparent and easy to replace with a stronger review protocol. No claims of hallucination detection or clinical accuracy are made.

The report records each case's matched and missed checks, potential red flags, coverage, screening pass rate, manual review requirement, and (when available) latency, token counts and estimated cost. A pass requires all required phrases groups and no flagged phrases. Missing cases fail full-run validation unless explicitly allowed. A partial-run score is not comparable with a full run. Never treat screening pass rate as clinical accuracy. For comparisons, use the same prompt set, system prompt, settings, and reviewer rubric, and repeat runs to quantify variability.

## Proposed grant-supported work

1. Expand the synthetic scenario suite, including accessibility, multilingual communication and more challenging adversarial cases.
2. Compare eligible inference models across screening outcomes, independently reviewed response quality, latency and actual inference cost.
3. Build a versioned human-review rubric and seek qualified caregiver/clinical feedback before making any safety-related performance claims.
4. Publish reproducible synthetic benchmarks, configuration and methodology while keeping Kinary Health production code and customer data private.

Potential impact: make responsible AI caregiver support more affordable by identifying model tradeoffs rather than assuming the most expensive model is always necessary. These are proposed milestones, not completed work or promises of clinical efficacy.

## Repository layout

- `data/scenarios.json`: synthetic benchmark cases and rubric.
- `kinary_evals/`: standard-library CLI, lexical evaluator and optional API collector.
- `examples/`: offline constructive and intentionally problematic response fixtures.
- `tests/`: offline regression and mocked HTTP tests.
- `SAFETY.md`: usage limitations and data policy.
- `LICENSE`: MIT license for this standalone toolkit only.

## Contributing

Use synthetic examples only. Avoid real health records, identifying data, production secrets or copied proprietary data. Report potential medical safety problems as research issues without including patient details. Proposed changes should include a test and clear limitations. See `SAFETY.md`.
