# LeadPilot AI

Prewise 48-hour AI Engineer evaluation. The goal is to turn Instagram and website enquiries into qualified CRM leads, follow-ups and consultation bookings with human oversight.

**Phase 2** provides authenticated simulated ingestion, CRM reads, identity resolution, audit history, status rules and transactional PostgreSQL or in-memory storage. The independent React starter does not query the API. No real provider, AI qualification, outreach, booking, dashboard or deployment is included.

## Phase 2.5 hosted setup

Hosted verification passed on LeadPilot-AI using the restricted application login and TLS hostname verification. The current local .env targets hosted storage. Do not repeat provisioning. Follow the [Supabase runbook](docs/architecture/database.md#supabase-setup). Never use an administrator connection in the application. With the restricted root .env configured, start from backend using `..\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log`. The local walkthrough below writes synthetic data and is for memory mode only.

## Local setup

Tested toolchain on Windows with Python 3.13, Node.js 24, npm 11 and Git. Run from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
```

The Python snapshot includes test dependencies. See .env.example for backend process variables. The backend loads LEADPILOT_ENV, LEADPILOT_API_KEY and DATABASE_URL from the repository root .env using python-dotenv without interpolation. Process variables win. For a fresh checkout copy .env.example to .env and replace the key placeholder privately with at least 32 random characters. Leave DATABASE_URL unset for local memory mode. Outside development set LEADPILOT_ENV and configure PostgreSQL. Never put credentials in client code or VITE_ variables.

For the memory walkthrough only, use a separate checkout without a hosted .env or DATABASE_URL process variable. The temporary process key below does not change database selection. Keep the key in this terminal and use it for the examples after starting Uvicorn as a background job or in a child process.

```powershell
cd backend
$env:LEADPILOT_API_KEY = [guid]::NewGuid().ToString("N")
$server = Start-Process ..\.venv\Scripts\python.exe -ArgumentList "-m uvicorn app.main:app --no-access-log" -WindowStyle Hidden -PassThru
```

Open [health](http://127.0.0.1:8000/health) for HTTP 200 and `{"status":"ok"}`. This checks process liveness only. [API docs](http://127.0.0.1:8000/docs) are available locally.

Start the UI from the root in a second terminal.

```powershell
cd frontend
npm.cmd run dev -- --host 127.0.0.1
```

Open the printed URL, normally [localhost](http://127.0.0.1:5173). Stop Vite with Ctrl+C. Stop the API in its original shell with Stop-Process -Id $server.Id.

## Checks from the root

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -m pytest -q
Pop-Location
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
```

## Implemented intake and proposed architecture

1. Channel adapters in API routes normalize Instagram and web events into Pydantic schemas. Deduplicate by source and event ID before processing.
2. LangGraph workflows coordinate Gemini extraction with versioned prompts. Preserve unknown fields. Validate model output before it enters application logic.
3. Deterministic services score Hot, Warm or Cold. Guardrails route sensitive or uncertain cases to review before outbound actions. This keeps scoring reproducible and auditable.
4. Repositories isolate Supabase PostgreSQL storage. Record decisions and action state so retries can avoid duplicate messages and Google Calendar bookings.
5. React, TypeScript and Tailwind CSS will provide the operator interface. Evaluate prompt versions on synthetic fixtures with Pandas and scikit-learn.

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
