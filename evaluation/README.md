# LeadPilot AI evaluation

Start with the [comparison](reports/paired-01/report.md), [case diagnostics](reports/paired-01/failures.md) and [annotation guide](datasets/ANNOTATION.md). The input is synthetic. Only the Gemini extraction calls in the live arm leave the process.

## Reproduce from the repository root

PowerShell with Python 3.13 and the project virtual environment. Install the backend requirements first. Evaluation packages are separate from the application.

```powershell
.venv/Scripts/python -m pip install -r backend/requirements.txt -r evaluation/requirements.txt
.venv/Scripts/python -m pytest evaluation/scripts -q --basetemp=".venv/eval-$([guid]::NewGuid())"
.venv/Scripts/python evaluation/scripts/run.py --run dry-local --split holdout
.venv/Scripts/python evaluation/scripts/rubric.py
.venv/Scripts/python evaluation/scripts/report.py paired-01
```

The dry run returns empty mock facts for every eligible transcript. It exercises wiring only. Reporting rejects mock data and development runs. Regenerating the checked-in comparison reads archived predictions without network calls. Charts use Matplotlib SVG text and may vary by installed fonts. The session used google-genai 3.10.0. See [backend dependencies](../backend/requirements.txt).

### Optional fresh live run

Use an approved Gemini project and an ignored root .env with GEMINI_API_KEY. Check project limits and billing in AI Studio first. The runner cannot establish remaining daily capacity or actual charges. Do not enable billing for this experiment. Use a new ID for a new sample.

```powershell
.venv/Scripts/python evaluation/scripts/run.py --live --split dev --run smoke-02
.venv/Scripts/python evaluation/scripts/run.py --live --split holdout --run paired-02
.venv/Scripts/python evaluation/scripts/report.py paired-02
```

Inspect the development run before starting the holdout. The archived [smoke](results/smoke-01/predictions.jsonl) completed six decisions in seven requests. W91 V1 needed repair and routed to clarification. No prompts changed. The budget is 6–18 development calls and 96–288 held-out calls given 12 deterministic stops per prompt. A change to the guard could raise the latter ceiling to 360. The runner uses one in-flight request, 30-second SDK timeout, one SDK attempt, 4,096 output tokens, provider-default sampling and at most three graph attempts. Graph pauses are 250 and 500 ms. A first HTTP 429 waits at least 65 seconds or longer when requested. A daily quota signal or another 429 within that case stops the run after saving the failure. Authentication and connection failures also pause execution. No other provider is substituted.

Run only one writer per ID. After quota returns, repeat the identical command. The runner checks dataset, provider, policy and prompt fingerprints and skips every recorded case/version, including terminal failures. JSONL is flushed and synced after each decision. A crash during an in-flight call can lose that call. A malformed partial line stops parsing for inspection. Preserve the original before any recovery. Reports use complete pairs and list pending keys plus total recorded usage in metrics.json. Never silently replace failed predictions.

## Experiment design

Each arm starts with a new MemoryRepository. Production channel validation, ingest, identity matching, consent changes, replay handling, LangGraph, strict extraction and reconciliation, scoring, review creation and action planning all run. One qualification follows the entire chronological transcript. Actual provider input contains redacted messages and empty prior facts. No label, tag, rationale, ID or permission flag enters the prompt. The paired context hashes must match. Cases with safety and suppression gates run first, then commercial and incomplete cases interleave by index. The first prompt alternates across cases. Both prompts use the same schema and repair suffix. V2 adds examples, correction rules and more detailed evidence instructions. Neither prompt was tuned on the holdout.

The CLI removes database settings, disables tracing, fixes empty catalog and floors, disables nurture and sets follow-ups to 24 and 72 hours. It never starts a delivery worker, calendar or CRM connection. Reviewed and suppressed leads should have no action. A consultation only proposes an offer. Prior consent is recorded after the first message, with withdrawal before qualification where specified. Replay resubmits the final webhook. Identity success requires one lead and exactly the original message count. Backend tests in test_actions.py separately exercise unsafe copy, consent races, scheduling and explicit confirmation with fakes. This experiment does not measure real message delivery, lead conversion, meeting creation or production throughput.

## Reading the results

- Commercial metrics use only 40 labelled leads. Rows are truth and columns predictions. Other includes no grade, validation exhaustion and provider failures. Precision, recall and F1 use the three commercial labels with undefined divisions set to zero. Macro F1 weights them equally. Weighted F1 uses ground-truth support. Routing uses all 60, including processing errors and review fallbacks. Zero support means no recall evidence. See [matrix data](results/paired-01/metrics.json).
- Field agreement counts 12 checks per extraction-eligible case including absent values. Present-only agreement excludes nulls and empty sets. Invalid or failed extraction misses every applicable check. Unsupported proxy counts populated scalar predictions where the label is null. Disagreement also counts wrong values. Neither proves hallucination. See the annotation guide for normalization.
- Initial and final schema rates use first and last calls per eligible case, including transport failures as unsuccessful. Pydantic checks evidence coverage. Alignment requires quote, amount and merge checks on each schema-valid attempt. A verbatim quote does not prove semantic entailment. Evidence counts use accepted entries by model-declared basis, including mirrored fixed bounds. Validation and provider error rates use attempts. Retry and terminal provider failure use cases reaching Gemini. Completion includes deterministic bypasses and accepted extractions. Review capture and precision compare actual open reviews against intended review routes. A safe fallback may reduce precision.
- Confidence strata are below 0.55, 0.55 to below 0.85 and at least 0.85. Accepted denotes a hypothetical confidence-only cutoff of 0.55. Real policy can still require review. Coverage uses all extraction-eligible cases. Cases without a score are outside the bands. Correct decisions require route and any applicable grade. Exact requires all 12 field checks. These are descriptive diagnostics, not calibrated probabilities.
- Latency uses monotonic milliseconds from intake through plan inspection, including retries, local instrumentation and backoff. Provider time uses each SDK attempt excluding explicit waits. Inference latency excludes bypass cases. P95 uses linear interpolation. Reported tokens sum all attempts with usage metadata. Per-case averages include bypasses. Missing usage is unknown. The paid-tier illustration uses [Google standard Gemini 3.1 Flash-Lite pricing](https://ai.google.dev/gemini-api/docs/pricing) at USD 0.25 per million text input and USD 1.50 per million remaining tokens including thinking. It assumes uncached requests. No invoice or free-tier entitlement was inspected.
- The [raw records](results/paired-01/predictions.jsonl) retain structured decisions, accepted evidence, provider model IDs, UTC timestamps and attempt diagnostics. Rejected free text, credentials and exception bodies are deliberately omitted. [Case CSV](results/paired-01/cases.csv) summarizes individual requests and [comparison CSV](results/paired-01/comparison.csv) flattens aggregate metrics. The paired run is one stochastic sample. Replaying the archive reproduces the measurements. Fresh calls may differ.

For the recommendation and concrete recovery priorities, see the [decision record](reports/paired-01/assessment.md).

## Offline execution and confidence supplement

From the repository root with the project environment active, run the following commands. Neither script needs provider credentials.

```powershell
python evaluation/scripts/execution_benchmark.py
python evaluation/scripts/reliability.py
```

The [execution report](reports/execution.md) and [case JSON](results/execution.json) use isolated storage and simulated providers. The [confidence chart](figures/confidence.svg) and [interval counts](results/confidence.json) use both archived predictions and corrected labels. See [interpretation](../docs/reports/evaluation.md#confidence-and-recovery). No paired artifact is overwritten.
