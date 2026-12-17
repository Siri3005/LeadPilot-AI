# LeadPilot AI

Prewise 48-hour AI Engineer evaluation. The goal is to turn Instagram and website enquiries into qualified CRM leads, follow-ups and consultation bookings with human oversight.

## Phase 6.5 workspace selection

Use PowerShell from the project root after Python setup. Choose one launch command. The demo uses temporary data, simulated messaging and a simulated calendar. Live Gemini qualification remains available when configured. Persistent CRM uses the configured restricted database, writes real records and never seeds examples or automatically sweeps pending work.

```powershell
# Demo Sandbox
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1 -Mode Sandbox

# Persistent CRM with simulated calendar and messaging
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1 -Mode Persistent
```

Open [the console](http://127.0.0.1:8765), enter the temporary passphrase chosen in the terminal and check the mode banner before submitting. Ctrl+C stops the foreground process. Use `-Port 8766` for a different loopback port. Consult the [mode and provider safeguards](docs/architecture/console.md) before running a due action. [Hosted verification](docs/reports/phase-6-5.md) records the evidence and limits.

## Demo workspace

After the Python setup below, run from the project root in PowerShell.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1
```

Choose a temporary passphrase when prompted, open [LeadPilot AI](http://127.0.0.1:8765) and sign in. This builds React and starts the local API and action worker together. The isolated workspace replays 20 synthetic conversations with simulated enquiry dates. New qualifications use Gemini. Booking and delivery are simulated. Stop with Ctrl+C. See the [architecture and security notes](docs/architecture/console.md) and [30-minute demo](docs/product/demo.md).

![Synthetic operator overview](docs/screenshots/overview.png)

**Phase 4** adds durable actions, consent, simulated Instagram and website delivery, operator handover and calendar booking. Phase 4.5 verified one real Google Calendar consultation with a provider-issued Meet link on a dedicated calendar. The approved event was cancelled and the CRM history retained. The Phase 6 console defaults to isolated storage.

## Phase 5 evaluation

The [live comparison](evaluation/reports/paired-01/report.md) covers 60 synthetic conversations per prompt on Gemini 3.1 Flash-Lite. V2 reached 85% commercial accuracy and 88.3% route accuracy. V1 reached 77.5% and 80%. V1 had higher Hot recall (14/15 versus 13/15), while V2 routed more Hot leads to consultation (13/15 versus 12/15). Four V2 extractions exhausted validation and went to review. See the [decision and limitations](evaluation/reports/paired-01/assessment.md), [failure analysis](evaluation/reports/paired-01/failures.md) and [reproduction guide](evaluation/README.md).

![Commercial comparison](evaluation/figures/paired-01/classification.svg)

## Phase 2.5 hosted setup

Hosted verification passed on LeadPilot-AI using the restricted application login and TLS hostname verification. The current local .env targets hosted storage. Do not repeat provisioning. Follow the [Supabase runbook](docs/architecture/database.md#supabase-setup). Never use an administrator connection in the application. With the restricted root .env configured, start from backend using `..\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log`. The local walkthrough below writes synthetic data and is for memory mode only.

## Local setup

Tested toolchain on Windows with Python 3.13, Node.js 24, npm 11 and Git. Run from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
```

The Python snapshot includes test dependencies. See .env.example for backend process variables. The backend loads the allowlisted database, API, model and scoring settings from the repository root .env using python-dotenv without interpolation. Process variables win. For a fresh checkout copy .env.example to .env and replace the key placeholder privately with at least 32 random characters. Leave DATABASE_URL unset for local memory mode. Outside development set LEADPILOT_ENV and configure PostgreSQL. Never put credentials in client code or VITE_ variables.

For the memory walkthrough only, use a separate checkout without a hosted .env or DATABASE_URL process variable. The temporary process key below does not change database selection. Keep the key in this terminal and use it for the examples after starting Uvicorn as a background job or in a child process.

```powershell
cd backend
$env:LEADPILOT_API_KEY = [guid]::NewGuid().ToString("N")
$server = Start-Process ..\.venv\Scripts\python.exe -ArgumentList "-m uvicorn app.main:app --no-access-log" -WindowStyle Hidden -PassThru
```

Open [health](http://127.0.0.1:8000/health) for HTTP 200 and `{"status":"ok"}`. This checks process liveness only. [API docs](http://127.0.0.1:8000/docs) are available locally.

This standalone API is separate from the console. Stop it with Stop-Process -Id $server.Id. Use the Phase 6 launcher for the authenticated UI.

## Checks from the root

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -m pytest -q
Pop-Location
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
```

## Implemented intake and proposed architecture

1. Channel adapters in API routes normalize Instagram and web events into Pydantic schemas. Deduplicate by source and event ID before processing.
2. LangGraph workflows coordinate Gemini extraction with versioned prompts. Preserve unknown fields. Validate model output before it enters application logic.
3. Deterministic services score Hot, Warm or Cold. Guardrails route sensitive or uncertain cases to review before outbound actions. This keeps scoring reproducible and auditable.
4. Repositories isolate Supabase PostgreSQL storage. Record decisions and action state so retries can avoid duplicate messages and Google Calendar bookings.
5. React, TypeScript and Tailwind CSS provide the operator interface. Evaluate prompt versions on synthetic fixtures with Pandas and scikit-learn.

Only install integration dependencies when their phase is approved. See [roadmap](ROADMAP.md), [engineering instructions](AGENTS.md) and [AI usage](AI_ASSISTANCE.md).

## Local API walkthrough

Use synthetic data only. In the backend terminal after startup, run the following. The server and client share the same temporary X-API-Key (minimum 32 characters). Keep this simulator on loopback. Swagger also accepts the key via Authorize.

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$headers = @{"X-API-Key"=$env:LEADPILOT_API_KEY}
function Submit-Example($channel, $sample) {
    Invoke-RestMethod -Method Post -Uri "$base/webhooks/$channel" -Headers $headers -ContentType "application/json" -InFile "tests/fixtures/$sample.json"
}
$first = Submit-Example instagram instagram
$first
Submit-Example instagram repeat
Submit-Example website second_channel
Invoke-RestMethod "$base/leads" -Headers $headers
Invoke-RestMethod "$base/leads/$($first.lead_id)" -Headers $headers
Invoke-RestMethod "$base/leads/$($first.lead_id)/activities" -Headers $headers
```

| Endpoint under /api/v1 | Response |
|---|---|
| POST /webhooks/instagram | message_id, sender_id and text required |
| POST /webhooks/website | submission_id and message required |
| GET /leads | Array ordered by creation, limit 1–100 (default 50), offset default 0 |
| GET /leads/{lead_id} | Lead with messages in receipt order |
| GET /leads/{lead_id}/activities | Activity array with event references, statuses and correlation IDs |

First delivery returns 201, for example:

```json
{"lead_id":"b10ffc60-9c6a-44ad-9de0-73b816322084","event_id":"ig-001","correlation_id":"2127032a-c92d-44fe-a46a-01f561511ba6","outcome":"created","duplicate":false}
```

Replay returns 200 with duplicate=true. The website follow-up returns 201 with outcome linked. For a review case, submit website/website then website/conflict after the walkthrough. The [ten fixtures](backend/tests/fixtures/) are development examples only. Unrecognized leads return 404, changed replay content 409, invalid data 422, invalid key 401 and unavailable storage or missing server key 503.

See [flow diagrams and state rules](docs/architecture/system.md), [decisions and failure modes](docs/architecture/decisions.md) and [ER diagram, dictionary and Supabase setup](docs/architecture/database.md). Database tests require a dedicated TEST_DATABASE_URL. Without it the default suite skips them.

## Phase 3 configuration

Python 3.13 was exercised with google-genai 3.10.0 and LangGraph 1.3.3. The default [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite) supports structured outputs. Override GEMINI_MODEL in the ignored root .env. PROMPT_VERSION defaults to v2. The masked local scripts/setup_gemini.py dialog installs GEMINI_API_KEY without echo. Restart the backend after changes. Recorded extraction fixtures are used in automated tests and the labelled demo replay. Never put a key in React, shell arguments or a fixture.

Migration [003](database/migrations/003_qualification.sql) has already run on LeadPilot-AI. Do not repeat it. For new databases apply it after 001 and role setup, then apply 004_actions.sql before starting this version. See the [workflow](docs/architecture/qualification.md), [rubric](docs/product/scoring.md), [prompt pack](prompts/README.md) and [decisions](docs/architecture/decisions.md).

### Authenticated examples

Use Swagger Authorize or a private X-API-Key header. Replace LEAD_ID with an existing synthetic conversation UUID. An explicit POST can call Gemini and persist a result. Ingestion is unchanged. For durable batch processing see the worker instructions in the workflow guide.

| HTTP | Path | Result |
|---|---|---|
| POST | /api/v1/leads/LEAD_ID/qualify | Synchronous run or immutable cached result |
| GET | /api/v1/leads/LEAD_ID/qualification | Current run, evidence and telemetry |
| GET | /api/v1/leads/LEAD_ID/score | Grade, points and individual contributions, or null if blocked |
| GET | /api/v1/leads/LEAD_ID/routing | Route, reason, missing fields and proposed questions |
| GET | /api/v1/human-reviews | Review cases with limit and offset |

Examples using the local walkthrough's authenticated client variables:

```powershell
$lead = $first.lead_id
Invoke-RestMethod -Method Post -Uri "$base/leads/$lead/qualify" -Headers $headers
Invoke-RestMethod "$base/leads/$lead/routing" -Headers $headers
```

Illustrative incomplete response:

```json
{"route":"clarify","reason":"Critical information missing","missing":["budget","timeline"],"questions":["What budget range and currency are you considering?","When would you like the project to be ready?"]}
```

Unconfigured Gemini returns 503 on trigger. Missing lead or current run returns 404. Concurrent conversation changes return 409 for retry. A stored review or error is an HTTP 200 decision, never permission to send.

### Verification boundaries

Offline pytest uses mock replies. Database tests require an explicitly configured local disposable TEST_DATABASE_URL with migration 003. LIVE_GEMINI=1 opts into tests/test_live_gemini.py for a single-call synthetic extraction and a separate bounded graph smoke test. The separate scripts/verify_qualification.py uses the approved target, persists a synthetic enquiry and checks idempotency via a new repository. It is not part of pytest. The local ignored secrets/qualification-scored.id keeps retries on the same conversation. A cached replay does not measure new model performance.

## Phase 4 operations

Read the [assignment matrix](docs/product/requirements.md), [action diagrams and policy](docs/architecture/actions.md), [API and recovery runbook](docs/architecture/actions-api.md) and [Google Calendar setup](docs/architecture/calendar.md). Migration 004 has already been applied to LeadPilot-AI. Do not repeat it.

Use a separate random OPERATOR_KEY of at least 32 characters and stable OPERATOR_ID UUID in the ignored root .env. Both are provisioned locally on this workstation. The API and operator headers are separate in Swagger. Never put either key in frontend code. Default to CALENDAR_PROVIDER=simulated and GOOGLE_EVENT_APPROVED=no. The two chat channels log simulated deliveries only.

From backend, run the API and worker in separate terminals:

```powershell
..\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log
..\.venv\Scripts\python.exe -m app.worker --loop
```

Alternatively, from the repository root use `.\scripts\dev.ps1` after checking your target. This starts the backend and worker, not the frontend. The hosted worker can process historical pending leads and incur Gemini usage. Use only synthetic conversations. No permanent scheduler is installed.

Assumptions for this evaluation include up to two clarification questions, conservative parking after 72 hours of silence, two permission-based follow-ups at 24 and 72 hours, and Cold parking unless explicitly enabled. This limits pressure on customers and separates missing facts from disinterest. The [scoring policy](docs/product/scoring.md) weights service fit, budget readiness, urgency and buying intent because they affect feasibility and near-term demand. These are uncalibrated design choices.

For isolated PostgreSQL tests apply migrations 001, 003 and 004 and grant the test login the backend group. The action verifier uses the isolated local target by default. Its --hosted mode writes synthetic records and uses Gemini for constrained copy. It never selects a real calendar. See the action runbook for verification boundaries.

## Phase 4.5 verification

On December 17, 2026, a synthetic website enquiry with deterministic extraction went through the qualification graph, availability, confirmation, real Google booking, duplicate replay and cancellation. The hosted audit showed one meeting, 21 action events and six lead activities. Both chat deliveries were simulated. No attendees were added. The test verified a Google-issued Meet URL without joining a call. Approval was scoped to that test process. The default calendar remains simulated.

Use [the calendar runbook](docs/architecture/calendar.md) for the read-only audit. Do not repeat the write flow without fresh approval.
