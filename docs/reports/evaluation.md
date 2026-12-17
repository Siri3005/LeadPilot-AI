# Does the more detailed prompt improve the next action?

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
