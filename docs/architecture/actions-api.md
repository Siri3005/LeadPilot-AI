# Operator API and worker runbook

Swagger is available at /docs. Prefix every path with /api/v1. All operations require X-API-Key. All mutations and review/failure endpoints below additionally require X-Operator-Key. Use a separate high-entropy secret and OPERATOR_ID UUID in the backend .env. A single operator credential is a development assumption. The client must never choose its operator identity.

| Method | Path | Purpose |
|---|---|---|
| GET | /leads/{lead_id}/actions | Inspect job state, due time and attempts |
| GET | /leads/{lead_id}/availability | Read current unexpired slot offers |
| POST | /actions/{key}/execute | Claim a due job. Future jobs stay scheduled |
| POST | /offers/{key}/confirm | Record exact offered slot and explicit consent, return booking job |
| GET | /leads/{lead_id}/meetings | Inspect confirmed or cancelled meetings and provider details |
| POST | /meetings/{key}/cancel | Queue cancellation |
| POST | /meetings/{key}/reschedule | Queue replacement offer and repeat confirmation |
| GET | /leads/{lead_id}/follow-ups | Simulated outbound history, including consultation replies |
| PUT | /leads/{lead_id}/preferences | Record explicit consent, withdrawal or suppression |
| GET | /reviews/pending | Open cases |
| GET | /reviews/{key} | Original conversation, evidence and resolution history |
| POST | /reviews/{key}/resolve | Apply controlled operator decision |
| GET | /actions/failed | Failed or unknown jobs |
| POST | /actions/{key}/retry | Recheck policy and reschedule an eligible reviewed failure |

An operator can run a scheduled offer, retrieve availability, copy an exact slot from the returned payload and confirm it. The returned job must execute before reporting a booking. The value below is a placeholder, not a proposed time.

```json
{"slot":"<exact ISO timestamp returned in slots>","confirmed":true}
```

Record affirmative consent only with evidence of a customer request. Use marketing=false for withdrawal and add opt_out=true for complete suppression.

```json
{"marketing":true,"source":"website","explicit":true}
```

Example review correction:

```json
{"decision":"correct","note":"Customer clarified the service","correction":{"service_requirement":"website"}}
```

Use approve, reject, clarify, correct, requalify, park or resolve. Corrections cannot change verified identity. The next qualification consumes an audited correction. Approval permits only a safe bounded clarification or an eligible consultation offer. It cannot override suppression or approve arbitrary message text. Sensitive and identity-conflict cases should be resolved manually. A 409 means stale, blocked or unavailable action. Authorization failures return 401 or 403.

## Running locally

From backend use `..\.venv\Scripts\python.exe -m app.worker --loop` to poll every 15 seconds. Omit --loop for a single pass. The worker processes up to 20 due jobs then up to 20 outstanding qualifications. The next poll executes newly planned jobs. From the root `.\scripts\dev.ps1` starts API and worker together. Stop with Ctrl+C. No OS scheduler is installed. Verify the selected database and provider before starting. The worker can process historical pending records and make real Gemini calls. Use synthetic data only.

If a provider result is ambiguous, inspect the provider first. A manual retry of an uncertain Google operation reconciles by event ID. A missing event after an uncertain creation requires investigation. Never bypass the offer, consent or time checks by editing database statuses. The simulated calendar can be used without OAuth. To inspect only the database, use the API without starting the worker.

### Verification boundaries

scripts/verify_actions.py uses deterministic extraction fixtures through the real qualification graph. The hosted check used live Gemini for one Warm template selection and a simulated writer for failure recovery. All calendar operations and outbound channels were simulated. The script advances the job clock instead of waiting days. scripts/verify_restart.py uses two separate processes and advances past lease expiry for one isolated clarification. Neither verification script runs the broad production sweep. The --hosted action check creates new synthetic cases each time.
