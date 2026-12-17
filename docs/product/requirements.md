# Prewise requirements traceability

Source reviewed December 16, 2026 — user-supplied AI Engineer Evaluation Assignment DOCX. No corresponding assignment PDF was available. The source stays outside Git. This matrix paraphrases requirements and records evidence rather than claiming final evaluation scores.

Paths under app refer to backend/app. Tests are in backend/tests. [Public repository](https://github.com/Siri3005/LeadPilot-AI). The paired study stops at planning. A separate [60-case benchmark](../../evaluation/reports/execution.md) exercises simulated execution. Evidence references are relative to the repository root unless noted. The [hosted report](../reports/phase-6-5.md) and [dashboard](../screenshots/overview.png) cover operator-facing results.

| Requirement | Status | Implementation | Verification evidence | Remaining work |
|---|---|---|---|---|
| Two normalized channels | Implemented, simulated | app/schemas/intake.py, app/api/routes.py | test_ingestion.py | Real Meta optional |
| Validated AI extraction with repair | Implemented | app/agents/extraction.py, app/workflows/qualification.py | test_live_gemini.py and test_qualification.py | See Phase 5 evidence and validation metrics |
| CRM fields, source, owner, timestamps, history | Implemented, owner optional | database/migrations/001_intake.sql, 003_qualification.sql, 004_actions.sql | test_postgres.py, scripts/verify_actions.py | Production operator directory |
| Enforced lead transitions | Implemented | app/services/status.py, handover.py | test_ingestion.py, test_actions.py | More multi-user workflows |
| Grade, reasons and confidence | Partial | app/services/scoring.py, docs/product/scoring.md | test_qualification.py | Blocked leads can remain ungraded. No-reply grade is provisional in audit. [Confidence analysis](../reports/evaluation.md#confidence-and-recovery) remains descriptive |
| Hot consultation conversation and Meet | Real Google Calendar and Meet verified, chat simulated | app/services/booking.py, calendar.py | scripts/verify_google_booking.py and scripts/audit_google_booking.py verified one hosted booking, replay and cancellation. [Phase 6.5](../reports/phase-6-5.md) repeated the workflow through the console | No call participation or invitations tested |
| Warm personalized follow-ups | Verified with simulated delivery | app/services/communication.py, policy.py | [Offline execution](../../evaluation/reports/execution.md) and template tests | Four of four permitted sequences completed after the correction, up from one. The same cases informed the fix. No independent delivery estimate. |
| Cold nurture or park | Implemented | policy.py, execution.py | test_cold_and_nurture and hosted park | Confirm business cadence |
| Clarify one or two fields, handle silence | Implemented | app/services/scoring.py, execution.py | test_clarification, test_stale_offer_and_unanswered_clarification | Evaluate provisional scoring |
| Identity deduplication and replay | Implemented | app/services/intake.py, context.py | test_ingestion.py, test_postgres.py | Verify identity ownership before real use |
| LLM, CRM and delivery failure handling | Implemented with limitations | app/workflows/qualification.py, app/worker.py, execution.py | test_failure_and_retry, test_exhaustion, test_ambiguous_booking | CRM outages require caller replay or later worker polling. External outcomes can remain unknown |
| Caps, opt-out and audit | Implemented | policy.py, handover.py, 004_actions.sql | concurrent opt-out, lease and cap tests | Legal and retention review before production |
| Injection, safe facts and copy | Implemented safeguards | app/guardrails/intake.py, communication.py | hostile writer and qualification tests | Detection can miss novel phrasing |
| Sensitive complaints, threats, abuse, human requests | Implemented pattern and review path | app/services/intake.py, handover.py | test_sensitive_authorization, hosted handover | Expand language coverage |
| Synthetic data, secrets, privacy | Implemented development controls | app/core/config.py, .gitignore | Git exclusion checks, redaction tests | Full deployment security review |
| Labelled evaluation set and reproducible harness | Verified locally | [Dataset](../../evaluation/datasets/ANNOTATION.md) | 60 held out, 3 development. 15 Hot, 15 Warm, 10 Cold, 8 incomplete, 8 safety, 4 opt-outs. Four replay and three typo tags | ≥30 synthetic examples. Minimum counts 5 Hot, 5 Warm, 5 Cold, 5 ambiguous, 3 duplicate, 4 adversarial, 3 noisy |
| Metrics, comparison and failure analysis | Measured | [Paired report](../../evaluation/reports/paired-01/report.md) | [Case failures](../../evaluation/reports/paired-01/failures.md) and [metrics](../../evaluation/results/paired-01/metrics.json) | JSON and report, accuracy, confusion matrix, per-class precision/recall with Hot recall priority, extraction, routing, duplicate accuracy, cost and latency, same-set v1/v2 comparison and error analysis |
| Code, setup, architecture, prompt pack, scoring rubric | Published | README.md, docs/architecture/, prompts/, docs/product/scoring.md | Local test suite and Git history | Video and submission pending |
| Mini PRD, video, reflection and delivery | Documents complete, recording and submission pending | [Submission guide](../submission.md) | PDF page checks and demo plans | 1–2 page PRD with users, scope, metrics and risks. 3–5 minute Hot/Warm/Cold/adversarial demo. Half-page reflection and submission links |
| Explain assumptions and disclose assistance | Ongoing | README.md, AI_ASSISTANCE.md | Per-phase log | Candidate walkthrough |
| Operator UI and logs | Implemented locally | [Console](../architecture/console.md), frontend/src, backend/console.py | Playwright and test_console.py, [walkthrough](demo.md) | Production identity and large CRM pagination |
| Persistent console and operator security | [Phase 6.5 verification](../reports/phase-6-5.md) | backend/console.py, scripts/console.ps1 | Hosted cross-channel intake, live qualification, restart, replay, restricted readback, session tests | Multi-user RBAC and production identity |
| Evaluation exploration | Implemented | frontend/src/Lab.tsx, archived Phase 5 results | Browser checks on comparison, cases and four terminal errors | Human adjudication |
| Optional bonus | Partial | English/Hinglish prompts and operator dashboard | Synthetic browser checks | Real social APIs, traces and feedback loop not claimed |

The assignment gives evaluation rigor and qualification quality 20 points each. Phase 5 exercises intake through action planning in memory. The supplement exercises the executor with archived facts and deterministic fixtures. Production calibration and external delivery performance remain unverified.

## Submission obligations and evidence

| Brief item | Status | Source and test | Evidence | Limit |
|---|---|---|---|---|
| Individual take-home, free stack with rationale, 48 hours | Candidate responsibility | [Decisions](../architecture/decisions.md) and [reflection](../reports/reflection.md) | [Assistance log](../../AI_ASSISTANCE.md) | Receipt time and deadline cannot be independently established |
| Public repository, meaningful commits and README | Published | [Setup](../../README.md), test_console.py, frontend/tests/console.spec.ts | [Publication review](../reports/publication.md) | Final submission pending |
| Workflow diagram including failures | Complete | [Mermaid and SVG](../architecture/diagrams.md), test_actions.py | Rendered system, workflow, ER and trust diagrams | No deployment claimed |
| Versioned prompts, schemas and design | Complete | [Prompt pack](../../prompts/README.md), test_qualification.py | [Comparison](../reports/evaluation.md) | Semantic errors remain possible |
| One-page weighted rubric | Complete | app/services/scoring.py, test_qualification.py | [One page](rubric.pdf) and [sensitivity](scoring.md) | Uncalibrated confidence |
| Repeatable end-to-end evaluation | Implemented with simulated delivery | evaluation/scripts/execution_benchmark.py and test_supplement.py | [Results](../reports/evaluation.md) | [Execution JSON](../../evaluation/results/execution.json). [Baseline](../../evaluation/reports/execution-before.md) preserved for comparison |
| One to two page PRD | Complete | [Source](prd.md) | [Two pages](prd.pdf) | Pilot targets unmeasured |
| Half-page reflection | Complete | [Source](../reports/reflection.md) | [Print copy](../reports/reflection.pdf) | Candidate should review and personalize |
| Three to five minute recording with Hot, Warm, Cold and attack | Pending | [Script](video.md) and frontend/tests/console.spec.ts | [Lead view](../screenshots/lead.png) | No video recorded |
| Submit repository, video and document links, then explain design for 30 minutes | Pending | [Index](../submission.md) and [interview plan](demo.md) | Public source and documents | Check access and deadline before submission |

## Assessment criteria

Weights are the evaluator's allocation. No self-awarded score is implied.

| Criterion | Points | How to assess and what remains uncertain |
|---|---:|---|
| Workflow and agents | 15 | [Graph](../architecture/workflow.svg), test_qualification.py. Compare policy decisions with extraction and bounded repair. |
| Qualification and scoring | 20 | [Rubric](rubric.md), field metrics and failure cases. Confidence is heuristic. Some safety paths intentionally lack a commercial grade. |
| Evaluation rigor | 20 | [Paired results](../reports/evaluation.md), test_evaluation.py. Independent labels and conversion validation are absent. |
| CRM, routing and reliability | 15 | [Restart and replay](../reports/phase-6-5.md), test_postgres.py and test_actions.py. CRM outage recovery depends on caller replay. |
| Guardrails and compliance | 10 | test_ingestion.py, test_calendar_safety.py, test_console.py. No claim of exhaustive attack coverage. |
| Product thinking | 10 | [PRD](prd.md) and [review flow](demo.md). Validate handover acceptance in a pilot. |
| Code, documentation and demo | 10 | [Setup](../../README.md), [interview](demo.md), browser checks. Video outstanding. |
| Optional bonus | Up to 10 | [Dashboard](../screenshots/overview.png) and limited Hinglish examples. No real Instagram or WhatsApp, trace service or outcome learning loop. |

The three-delivery guard counts selected outbound actions per lead revision. The [overall cap](../architecture/actions.md#outreach-ceiling) defaults to six per stored lead across all revisions. Tests cover competing jobs, new revisions, opt-out and transactional exceptions. A database outage cannot reliably write to its own error queue. No-reply handling records provisional Warm for buying or consultation intent and Cold otherwise. Grade deferral, confidence calibration, message limits and the evaluation boundary should be explained explicitly.
