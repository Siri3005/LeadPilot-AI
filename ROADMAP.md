# Development roadmap

The mandatory scope follows the supplied project objective. The sequence is proposed for the 48-hour evaluation. Later phases require approval.

## Mandatory

1. **Foundation (complete)** — local API and UI, reproducible dependencies, health test and contributor documentation.
2. **Intake and CRM (implemented)** — simulated channels, transactional repositories, conflict review and audit history. Local PostgreSQL verified. Hosted Supabase verified separately.
   - **Phase 2.5 (complete)** — restricted access, TLS, schema, replay, persistence and application log checks passed on LeadPilot-AI. Phase 3 requires separate approval.
3. **Qualification** — extract structured requirements with Gemini and LangGraph. Validate with Pydantic, preserve missing facts and apply documented Hot/Warm/Cold rules. Test threshold boundaries and route sensitive or uncertain cases to human review.
4. **Actions** — implement review decisions, consent-aware follow-ups and Google Calendar consultation booking. Test cancellations, retries, duplicate prevention and blocked actions with provider doubles.
5. **Evaluation and handoff** — show CRM and review state in React. Compare prompt versions on labeled synthetic cases using Pandas and scikit-learn. Report extraction accuracy, per-class precision and recall, review misses and known limitations. Demonstrate both channels through booking or review.

## Optional bonuses

After mandatory checks pass, consider an operator audit timeline, funnel analytics and multilingual synthetic evaluation. Keep a separate record of any provider behavior left unverified.
