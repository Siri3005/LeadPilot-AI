# Development roadmap

The mandatory scope follows the supplied project objective. The sequence is proposed for the 48-hour evaluation. Later phases require approval.

## Mandatory

1. **Foundation (complete)** — local API and UI, reproducible dependencies, health test and contributor documentation.
2. **Intake and CRM (implemented)** — simulated channels, transactional repositories, conflict review and audit history. Local PostgreSQL verified. Hosted Supabase verified separately.
   - **Phase 2.5 (complete)** — restricted access, TLS, schema, replay, persistence and application log checks passed on LeadPilot-AI. Phase 3 requires separate approval.
3. **Qualification (implemented)** — Gemini and LangGraph, validated evidence, deterministic scoring, review and proposed questions. Hosted success and review paths verified. See Phase 5 for the comparison. Calibration remains open.
4. **Actions (implemented with simulated channels and calendar)** — queue, consent, handover and hosted synthetic workflows verified.
   - **Phase 4.5 (verified)** — real Google OAuth, availability, one Meet-enabled event, replay, hosted readback and cancellation verified on the dedicated test calendar. No attendees or invitations.
5. **Evaluation** — [paired Gemini benchmark](evaluation/README.md), frozen synthetic annotations, isolation tests, field and decision metrics, rubric sensitivity and failure analysis.

6. **Operator console (implemented)** — nine responsive pages plus lead details, protected operator actions, an isolated demonstration worker, Evaluation Lab and [walkthrough](docs/product/demo.md).

   - **Phase 6.5** — explicit Sandbox and Persistent launch options, scoped hosted verification, session isolation, provider checks, score history and month grid. See [verification](docs/reports/phase-6-5.md). Multi-user identity, role-based access control, and scalable CRM pagination remain future work.

Submission materials, mini PRD, video and reflection remain outside this phase and require separate approval.

## Optional bonuses

After mandatory checks pass, consider an operator audit timeline, funnel analytics and multilingual synthetic evaluation. Keep a separate record of any provider behavior left unverified.

## Phase 7 submission readiness

[Public repository](https://github.com/Siri3005/LeadPilot-AI) published. The [review package](docs/submission.md) includes archived execution and confidence analysis. Video recording and final submission remain pending.
