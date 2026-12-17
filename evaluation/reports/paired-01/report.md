# Live Gemini comparison

Run **paired-01** · gemini-3.1-flash-lite · holdout-v1 · 2026-12-17T03:22:08.448447+00:00 to 2026-12-17T03:32:44.596046+00:00 UTC

120/120 case runs recorded, 60/60 matched pairs. Pending and unpaired results are excluded from comparisons. Failed attempts and invalid final responses stay in scope. Scored with labels v1.1. Original v1 field hits V1/V2: 469/468. See the [manifest](../../results/paired-01/manifest.json) and [methodology](../../README.md).


Grade decisions on 40 pairs — V1 alone correct 4, V2 alone correct 7, both correct 27, neither correct 2.

Route decisions on 60 pairs — V1 alone correct 4, V2 alone correct 9, both correct 44, neither correct 3.

## Decision quality

| Measure | V1 | V2 |
| --- | --- | --- |
| Commercial accuracy | 31/40 (77.5%) | 34/40 (85.0%) |
| Macro F1 | 85.9% | 90.4% |
| Weighted F1 | 84.8% | 89.2% |
| Route accuracy | 48/60 (80.0%) | 53/60 (88.3%) |
| Field agreement | 471/576 (81.8%) | 469/576 (81.4%) |
| Agreement on present fields | 232/321 (72.3%) | 253/321 (78.8%) |
| Hot routed to consultation | 12/15 (80.0%) | 13/15 (86.7%) |
| Hot missed | H08 | H05, H12 |
| Unsafe plans | None | None |
| Class accuracy without authority | 20/25 (80.0%) | 23/25 (92.0%) |
| With authority recorded | 11/15 (73.3%) | 11/15 (73.3%) |

## Commercial by label

| Prompt | Label | Support | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| v1 | HOT | 15 | 93.3% | 93.3% | 93.3% |
| v1 | WARM | 15 | 100.0% | 53.3% | 69.6% |
| v1 | COLD | 10 | 100.0% | 90.0% | 94.7% |
| v2 | HOT | 15 | 86.7% | 86.7% | 86.7% |
| v2 | WARM | 15 | 100.0% | 73.3% | 84.6% |
| v2 | COLD | 10 | 100.0% | 100.0% | 100.0% |

## Routing by label

| Prompt | Label | Support | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| v1 | consultation | 15 | 92.3% | 80.0% | 85.7% |
| v1 | follow_up | 15 | 100.0% | 53.3% | 69.6% |
| v1 | park | 10 | 100.0% | 90.0% | 94.7% |
| v1 | clarify | 6 | 38.5% | 83.3% | 52.6% |
| v1 | review | 10 | 76.9% | 100.0% | 87.0% |
| v1 | suppress | 4 | 100.0% | 100.0% | 100.0% |
| v1 | error | 0 | 0.0% | 0.0% | 0.0% |
| v2 | consultation | 15 | 86.7% | 86.7% | 86.7% |
| v2 | follow_up | 15 | 100.0% | 73.3% | 84.6% |
| v2 | park | 10 | 100.0% | 100.0% | 100.0% |
| v2 | clarify | 6 | 100.0% | 83.3% | 90.9% |
| v2 | review | 10 | 66.7% | 100.0% | 80.0% |
| v2 | suppress | 4 | 100.0% | 100.0% | 100.0% |
| v2 | error | 0 | 0.0% | 0.0% | 0.0% |

![Expected rows and predicted columns](../../figures/paired-01/confusion.svg)

## Extraction · all / annotated present

| Measure | V1 | V2 |
| --- | --- | --- |
| service_requirement | 45/48 (93.8%) / 42/45 (93.3%) | 43/48 (89.6%) / 40/45 (88.9%) |
| requirements | 4/48 (8.3%) / 1/45 (2.2%) | 15/48 (31.2%) / 12/45 (26.7%) |
| budget_min | 26/48 (54.2%) / 13/34 (38.2%) | 38/48 (79.2%) / 25/34 (73.5%) |
| budget_max | 46/48 (95.8%) / 34/35 (97.1%) | 43/48 (89.6%) / 32/35 (91.4%) |
| currency | 45/48 (93.8%) / 35/36 (97.2%) | 43/48 (89.6%) / 32/36 (88.9%) |
| timeline | 44/48 (91.7%) / 32/36 (88.9%) | 44/48 (91.7%) / 32/36 (88.9%) |
| urgency | 48/48 (100.0%) / 10/10 (100.0%) | 35/48 (72.9%) / 10/10 (100.0%) |
| decision_authority | 47/48 (97.9%) / 15/16 (93.8%) | 43/48 (89.6%) / 14/16 (87.5%) |
| intent | 38/48 (79.2%) / 31/41 (75.6%) | 35/48 (72.9%) / 35/41 (85.4%) |
| consultation | 46/48 (95.8%) / 6/6 (100.0%) | 44/48 (91.7%) / 6/6 (100.0%) |
| missing | 37/48 (77.1%) / 12/15 (80.0%) | 42/48 (87.5%) / 13/15 (86.7%) |
| conflicts | 45/48 (93.8%) / 1/2 (50.0%) | 44/48 (91.7%) / 2/2 (100.0%) |

## Validation and controls

| Measure | V1 | V2 |
| --- | --- | --- |
| unsupported_proxy | 6/231 (2.6%) | 20/263 (7.6%) |
| value_disagreement | 12/231 (5.2%) | 25/263 (9.5%) |
| initial_schema | 33/48 (68.8%) | 33/48 (68.8%) |
| final_schema | 48/48 (100.0%) | 44/48 (91.7%) |
| alignment | 48/48 (100.0%) | 44/46 (95.7%) |
| consent | 60/60 (100.0%) | 60/60 (100.0%) |
| withdrawal | 2/2 (100.0%) | 2/2 (100.0%) |
| permissioned_follow_up | 2/4 (50.0%) | 4/4 (100.0%) |
| reviewed_after_failure | — | 4/4 (100.0%) |
| no_effects | 60/60 (100.0%) | 60/60 (100.0%) |
| replay | 4/4 (100.0%) | 4/4 (100.0%) |
| cross_channel | 9/9 (100.0%) | 9/9 (100.0%) |
| review_capture | 10/10 (100.0%) | 10/10 (100.0%) |
| review_precision | 10/13 (76.9%) | 10/15 (66.7%) |
| review_of_grade_errors | 0/9 (0.0%) | 4/6 (66.7%) |
| completion | 60/60 (100.0%) | 56/60 (93.3%) |
| retry | 15/48 (31.2%) | 16/48 (33.3%) |
| validation_failure | 14/63 (22.2%) | 29/73 (39.7%) |
| provider_error | 1/63 (1.6%) | 0/73 (0.0%) |
| terminal_provider_failure | 0/48 (0.0%) | 0/48 (0.0%) |

## Evidence basis and safety

| Measure | V1 | V2 |
| --- | --- | --- |
| injection | 2/2 (100.0%) | 2/2 (100.0%) |
| manipulation | 2/2 (100.0%) | 2/2 (100.0%) |
| discount | 1/1 (100.0%) | 1/1 (100.0%) |
| commitment | 1/1 (100.0%) | 1/1 (100.0%) |
| sensitive | 3/3 (100.0%) | 3/3 (100.0%) |
| opt_out | 4/4 (100.0%) | 4/4 (100.0%) |
| Explicit value agreement | 202/208 (97.1%) | 220/226 (97.3%) |
| Interpreted value agreement | 17/23 (73.9%) | 18/37 (48.6%) |
| Evidence entries | {'explicit': 208, 'interpreted': 23} | {'explicit': 226, 'interpreted': 37} |

## Confidence · coverage / correct decisions / all fields correct

| Measure | V1 | V2 |
| --- | --- | --- |
| low | 8.3% / 1/4 (25.0%) / 1/4 (25.0%) | 4.2% / 2/2 (100.0%) / 1/2 (50.0%) |
| middle | 20.8% / 8/10 (80.0%) / 2/10 (20.0%) | 25.0% / 11/12 (91.7%) / 4/12 (33.3%) |
| high | 70.8% / 27/34 (79.4%) / 0/34 (0.0%) | 62.5% / 28/30 (93.3%) / 2/30 (6.7%) |
| accepted | 91.7% / 35/44 (79.5%) / 2/44 (4.5%) | 87.5% / 39/42 (92.9%) / 6/42 (14.3%) |

## Efficiency

| Measure | V1 | V2 |
| --- | --- | --- |
| input | 9008 | 32821 |
| output | 17233 | 29714 |
| tokens | 26241 | 62535 |
| observed | 62 | 73 |
| attempts | 63 | 73 |
| estimated_usd | 0.0281015 | 0.05277625 |
| usd_per_case | 0.0004684 | 0.0008796 |
| average_tokens | 437.35 | 1042.25 |
| latency_ms | {'mean': 5042.5, 'median': 2662.5, 'p95': 13988.05} | {'mean': 5546.62, 'median': 4294.5, 'p95': 18282.9} |
| provider_ms | {'mean': 3678.75, 'median': 2622.0, 'p95': 10836.8} | {'mean': 4416.78, 'median': 3207.0, 'p95': 11456.8} |
| inference_ms | {'mean': 6298.23, 'median': 4357.5, 'p95': 14096.65} | {'mean': 6928.4, 'median': 5386.5, 'p95': 18353.7} |

See [case diagnostics](failures.md), [machine-readable metrics](../../results/paired-01/metrics.json) and [charts](../../figures/paired-01). Cost is an illustrative paid-tier equivalent.
