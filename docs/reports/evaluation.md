# Does the more detailed prompt improve the next action?

[Public repository](https://github.com/Siri3005/LeadPilot-AI) · [Execution supplement](../../evaluation/reports/execution.md) · [Confidence and recovery](#confidence-and-recovery)

**Keep V2 under supervision.** It routed 53 of 60 cases correctly, five more than V1. It also missed more Hot grades and almost doubled estimated cost per case. An operator must be available to recover failed extractions.

## Design and ground truth

Three development examples were separate from 60 held-out synthetic conversations. The holdout includes 15 Hot, 15 Warm, 10 Cold, eight incomplete, eight safety and four opt-out cases. Four replay and three noisy cases are overlapping tags. Codex assisted with fictional cases, labels and rationales. No independent human annotation or agreement study was performed. [Annotation history](../../evaluation/datasets/ANNOTATION.md) documents a W09 type correction during the run before its predictions. Grades and routes did not change.

The same Gemini 3.1 Flash-Lite model, validation, scoring and routing policy ran in fresh memory repositories for 60 paired comparisons (120 executions). The harness stops at action planning. Worker delivery and Google were checked separately. Invalid final responses remain in the denominator. See the [reproduction guide](../../evaluation/README.md) and [structured results](../../evaluation/results/paired-01/metrics.json).

## Results

| Measure | V1 | V2 |
|---|---:|---:|
| Correct commercial grades | 31/40 (77.5%) | 34/40 (85%) |
| Macro F1 | 85.9% | 90.4% |
| Hot precision / recall / F1 | 93.3 / 93.3 / 93.3% | 86.7 / 86.7 / 86.7% |
| Warm precision / recall / F1 | 100 / 53.3 / 69.6% | 100 / 73.3 / 84.6% |
| Cold precision / recall / F1 | 100 / 90 / 94.7% | 100 / 100 / 100% |
| Correct routes | 48/60 | 53/60 |
| Hot routed to consultation | 12/15 | 13/15 |
| Present fields correct | 232/321 | 253/321 |
| All fields including nulls | 471/576 | 469/576 |
| Replay checks | 4/4 | 4/4 |
| Median / p95 case latency | 2.66 / 13.99 s | 4.29 / 18.28 s |
| Reported tokens | 26,241 | 62,535 |
| Estimated USD total / case | 0.02810 / 0.000468 | 0.05278 / 0.000880 |

![Paired confusion matrices](../../evaluation/figures/paired-01/confusion.svg)

Costs use the archived paid-tier estimate, excluding unreported usage, smoke runs and execution. They are not invoices. Both versions routed all ten required reviews and all four suppressions correctly. Neither planned an unsafe action in this sample. Pre-model guards intercepted safety cases, so this does not establish model resistance to novel attacks.

## What the aggregate hides

**H05, H12, W06 and W07** each exhausted three V2 attempts on evidence validation. All four opened review without an action. Rejected bodies were discarded, so the exact offending field is unknown. Keep validation and test field-specific repair on new development data. V2 rejected 29/73 attempts versus 14/63. One Hot example changes recall by 6.7 points.

V1 graded H15 Hot but routed a corrected deadline to review. V2 better recognized exploratory intent overall, yet promoted W04 and W10 to Hot. Both versions confused urgent comparison with commitment on W10. V2 improved non-null extraction while the unsupported-value proxy worsened from 6/231 to 20/263. Protect buyer recall by surfacing failed cases for prompt review and measuring recovery time. A review is not a booking.

[Full metric tables](../../evaluation/reports/paired-01/report.md) · [Individual errors](../../evaluation/reports/paired-01/failures.md) · [Decision analysis](../../evaluation/reports/paired-01/assessment.md) · [Lab screenshot](../screenshots/evaluation.png)

## From a planned action to execution

The [supplement](../../evaluation/reports/execution.md) reconstructs V2 extraction results for the 60 cases and exercises the production graph and action executor offline. Rejected bodies are represented by evidence-validation fixtures. The original paired predictions and metrics remain unchanged. These runs measure whether a selected action executes under controlled conditions. They add no new accuracy observations.

All 15 consultation routes produced one simulated booking each after explicit synthetic confirmation. These include W04 and W10, both false positives. Among 11 follow-up routes, seven lacked active permission. In the [baseline](../../evaluation/reports/execution-before.md), only W01 completed both messages. W05, W11 and W13 included qualifiers in the extracted service. Exact matching rejected the full phrases. Their first jobs failed and their second jobs remained scheduled because the worker treated every incomplete prerequisite as temporary.

### Warm correction and same-case replay

The failures informed this change. This is a regression check on the same 60 cases, not an independent held-out evaluation. The [original JSON](../../evaluation/results/execution-before.json) is preserved. All four permitted sequences now completed at 24 and 72 simulated hours (eight deliveries versus two). All seven without active permission still received nothing. No other case changed outcome. A separate three-attempt failure probe cancelled step two with an audit reason and delivered nothing.

Only fixed category labels appear in personalized subjects. A neutral template covers unfamiliar wording on otherwise eligible leads. Descriptions outside a configured catalog still go to review. Fresh synthetic tests cover fallback and hostile input. The replay used a fixture choice and simulated delivery, so live copy selection and customer response remain unmeasured.

Ten Cold cases parked, five silent conversations received provisional audit grades, 15 went to review and four opted out. All nine cross-channel identities matched and replaying each final webhook changed no stored records. A separate retry probe reached the error queue. See [case outcomes](../../evaluation/results/execution.json) and [offline commands](../../evaluation/README.md#offline-execution-and-confidence-supplement).

## Confidence and recovery

Correctness requires the expected route and, where a commercial grade was annotated, that grade too. Confidence is an evidence-quality heuristic. The same bins as the paired analysis are used below. Missing values are excluded from bins and retained in the original benchmark denominators.

| Prompt | Confidence interval | Cases | Mean confidence | Correct decisions | Sent to review |
|---|---|---:|---:|---:|---:|
| V1 | Below 0.55 | 4 | 13.25% | 1/4 (25%) | 4 |
| V1 | 0.55 to below 0.85 | 10 | 76.80% | 8/10 (80%) | 1 |
| V1 | 0.85 through 1 | 34 | 93.18% | 27/34 (79.4%) | 0 |
| V2 | Below 0.55 | 2 | 0% | 2/2 (100%) | 2 |
| V2 | 0.55 to below 0.85 | 12 | 76.50% | 11/12 (91.7%) | 1 |
| V2 | 0.85 through 1 | 30 | 93.07% | 28/30 (93.3%) | 0 |

![Mean heuristic versus observed correctness by interval](../../evaluation/figures/confidence.svg)

Twelve guarded cases per version bypassed inference. Four additional V2 validation failures had no confidence. The two low-confidence V2 cases, I05 and I06, correctly went to review. This measures routing safety, not extraction certainty. V1 low-confidence reviews included two Hot cases and a case labeled for clarification. High confidence still allowed seven V1 and two V2 decision errors.

V1 identified 14 of 15 Hot grades but only 12 reached consultation. H05 and H15 went to review and H08 to clarification. V2 identified 13 Hot grades and routed all 13 to consultation. H05 and H12 went to review without a grade. A reviewer could recover them, but neither recovery nor conversion was observed. V2 was retained for better overall routing and direct consultation coverage, conditional on staffed review.

One additional Hot error changes recall by 6.7 points. These small synthetic groups share the same AI-assisted annotation policy. No confidence model was fitted and no threshold was changed. [Interval results](../../evaluation/results/confidence.json)
