# Prewise requirements traceability

Source reviewed December 16, 2026 — user-supplied AI Engineer Evaluation Assignment DOCX. No corresponding assignment PDF was available. The source stays outside Git. This matrix paraphrases requirements and records evidence rather than claiming final evaluation scores.

Paths under app refer to backend/app. Tests are in backend/tests. Status reflects the Phase 4 boundary.

| Requirement | Status | Implementation | Verification evidence | Remaining work |
|---|---|---|---|---|
| Two normalized channels | Implemented, simulated | app/schemas/intake.py, app/api/routes.py | test_ingestion.py | Real Meta optional |
| Validated AI extraction with repair | Implemented | app/agents/extraction.py, app/workflows/qualification.py | test_live_gemini.py and test_qualification.py | See Phase 5 evidence and validation metrics |
| CRM fields, source, owner, timestamps, history | Implemented, owner optional | database/migrations/001_intake.sql, 003_qualification.sql, 004_actions.sql | test_postgres.py, scripts/verify_actions.py | Production operator directory |
| Enforced lead transitions | Implemented | app/services/status.py, handover.py | test_ingestion.py, test_actions.py | More multi-user workflows |
| Grade, reasons and confidence | Partial | app/services/scoring.py, docs/product/scoring.md | test_qualification.py | Blocked leads can remain ungraded. No-reply grade is provisional in audit. Validate thresholds |
| Hot consultation conversation and Meet | Real Google Calendar and Meet verified, chat simulated | app/services/booking.py, calendar.py | scripts/verify_google_booking.py and scripts/audit_google_booking.py verified one hosted booking, replay and cancellation. [Phase 6.5](../reports/phase-6-5.md) repeated the workflow through the console | No call participation or invitations tested |
| Warm personalized follow-ups | Implemented with explicit consent | app/services/communication.py, policy.py | Hosted Gemini selection, simulated delivery, template tests | Evaluate copy quality |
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
| Code, setup, architecture, prompt pack, scoring rubric | Available locally | README.md, docs/architecture/, prompts/, docs/product/scoring.md | Local test suite and Git history | Public repository requires later approval |
| Mini PRD, video, reflection and delivery | Deferred | docs/product/, docs/reports/ | No submission made | 1–2 page PRD with users, scope, metrics and risks. 3–5 minute Hot/Warm/Cold/adversarial demo. Half-page reflection and submission links |
| Explain assumptions and disclose assistance | Ongoing | README.md, AI_ASSISTANCE.md | Per-phase log | Candidate walkthrough |
| Operator UI and logs | Implemented locally | [Console](../architecture/console.md), frontend/src, backend/console.py | Playwright and test_console.py, [walkthrough](demo.md) | Production identity and large CRM pagination |
| Persistent console and operator security | [Phase 6.5 verification](../reports/phase-6-5.md) | backend/console.py, scripts/console.ps1 | Hosted cross-channel intake, live qualification, restart, replay, restricted readback, session tests | Multi-user RBAC and production identity |
| Evaluation exploration | Implemented | frontend/src/Lab.tsx, archived Phase 5 results | Browser checks on comparison, cases and four terminal errors | Human adjudication |
| Optional bonus | Partial | English/Hinglish prompts and operator dashboard | Synthetic browser checks | Real social APIs, traces and feedback loop not claimed |

The assignment gives evaluation rigor and qualification quality 20 points each. Phase 5 exercises intake through action planning in memory. Downstream execution is separately regression tested. Production calibration and external delivery performance remain unverified.
